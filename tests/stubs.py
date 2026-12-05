"""Offline stand-ins shared by tests (no network)."""

from __future__ import annotations

from langchain_core.messages import AIMessage


class StubChatModel:
    """Minimal stand-in for a LangChain chat model: returns scripted AIMessages in order."""

    model = "stub-model"

    def __init__(self, replies):
        self.replies = list(replies)
        self.bound_tools = None
        self.prompts = []
        self.unscripted = 0

    def bind_tools(self, tools, **kwargs):
        self.bound_tools = (tools, kwargs)
        return self

    def invoke(self, messages):
        self.prompts.append(messages)
        if not self.replies:
            # Out of script: answer in text (no tool call), which the decider records as a rejection.
            # Lets older tests ignore steps added later (e.g. the final report); count with .calls.
            self.unscripted += 1
            return AIMessage(content="(stub: no scripted reply)")
        return self.replies.pop(0)


def reply(inp: int = 100, out: int = 20, tool_calls=None, content: str = "") -> AIMessage:
    return AIMessage(
        content=content,
        tool_calls=tool_calls or [],
        usage_metadata={"input_tokens": inp, "output_tokens": out, "total_tokens": inp + out},
    )


def call(name: str, **args) -> dict:
    return {"name": name, "args": args, "id": f"call-{name}"}


def make_pdf(path, pages: list[list[str]]) -> None:
    """Write a tiny text PDF for tests: one inner list of text lines per page."""

    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    objs: list[bytes] = []
    n = len(pages)
    page_ids = [4 + 2 * i for i in range(n)]
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(f"<< /Type /Pages /Kids [{' '.join(f'{p} 0 R' for p in page_ids)}] /Count {n} >>".encode())
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for i, lines in enumerate(pages):
        body = "BT /F1 10 Tf 12 TL 40 760 Td " + " ".join(f"({esc(line)}) Tj T*" for line in lines) + " ET"
        stream = body.encode("latin-1")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> "
                    f"/Contents {page_ids[i] + 1} 0 R >>".encode())
        objs.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for k, obj in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{k} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    with open(path, "wb") as f:
        f.write(bytes(out))
