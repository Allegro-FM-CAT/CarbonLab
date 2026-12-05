# Worker image (owner: Li)

TODO (Dec 5): a Dockerfile with pinned Python, ASE, LAMMPS and the Tersoff carbon potential file.
Check that it builds on both machines' CPU architectures (Apple Silicon vs. Intel/AMD).

Recommended run mode (PLAN_FINAL.md C11): one fresh container per job, e.g.
`docker run --rm --network none --cpus 2 --memory 2g --user <non-root> -v <job folder>:/job carbonlab-worker:<version>`
with only that job's folder mounted and no host credentials, home folder or database.
