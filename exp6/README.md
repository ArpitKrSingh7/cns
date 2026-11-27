# Exp 6 lab kit

Files in this folder:

- `local.rules`: four Snort 3 rules for ping, repeated SYNs, SSH SYNs, and a raw HTTP traversal URI.
- `nftables.conf`: the requested inet filter policy for Ubuntu `192.168.56.10`.
- `runbook.md`: bounded setup, configuration, and test commands, in the lab's required order.
- `report.html`: report source used to generate `../CS23I1022 Exp6.pdf`.
- `build_pdf.py`: stamps the required footer after LibreOffice renders `report.html`.

The PDF is a prepared report draft. It explicitly marks VM outputs and screenshots as pending because this workspace has no running lab VMs and Snort is not installed here. Capture the actual VM evidence before submitting it as an executed experiment. To rebuild it, render `report.html` to `/tmp/report.pdf` with LibreOffice, then run `python3 exp6/build_pdf.py` to add the student/page footer and copy the finished file to the workspace root.
