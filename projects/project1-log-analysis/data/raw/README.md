# Raw data for log analysis

This directory contains synthetic log files generated for educational
and laboratory purposes.

These files should remain unchanged to ensure reproducibility,
tracebility and data integrity.


## Purpose

The logs simulate realistic cybersecurity scenarios such as:

- SSH brute-force attempts
- Firewall activity 
- Web server access logs
- Authentication events 

They are used to demonstrate:

- Log parsing 
- Data preprocessing
- Pattern detection
- Security-focused data analytics


## Included Log Types

Examples of log files:

- `auth.log` - SSH authentication logs
- `ssh_bruteforce.log` - Script-generated SSH log with injected attacks and benign traffic
- `ssh_bruteforce.truth.json` - Ground truth for `ssh_bruteforce.log` (injected attacks and benign IPs)
- `firewall.log` - Firewall activity records
- `apache_access.log` - Web server access logs
- `web_access.log` - HTTPS request logs
- `sample.csv` - Structured sample dataset
- `empty.log` - Edge-case testing file
- `non_supported_ext.img` - File used for negative test validation

## Data Nature

These datasets are:

- Synthetic (manually created, AI-generated, or script-generated)
- Non-production
- Safe for public distribution 
- Designed for testing edge cases and validation

No sensitive or real production data is included.


## Important

Do not modify raw files directly.

All preprocessing and transformations must occur in:

data/processed/

`ssh_bruteforce.log` and its `.truth.json` are produced by
`python -m scripts.generate_logs` with a fixed seed (42), so regenerating
them yields identical files. Do not edit them by hand.
