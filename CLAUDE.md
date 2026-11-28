# Rules for this repository

1. **Document every step.** Any change to setup, firmware, wiring, the add-on,
   or a decision gets written down in `docs/` in the same commit, so the whole
   system can be rebuilt from this repo alone if something breaks. Record what
   was tried and failed too (`docs/troubleshooting.md`, `docs/decisions.md`).
   Add an entry to `docs/changelog.md` for every change.
2. **No private data.** No names of people or robots, passwords, tokens, IPs,
   hostnames, Wi-Fi details, emails or locations. Use placeholders such as
   `vacuum1`, `<HA_HOST_IP>`, `!secret ...`. Grep before every push. The repo
   is meant to become a public Home Assistant community contribution.
3. Generic naming everywhere; metric units.
