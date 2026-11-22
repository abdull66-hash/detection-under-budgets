# Ethics and scope

## Purpose
This repository is defensive research. It studies how much attack detection survives when monitoring, storage or an attacker's effort is limited. The aim is to understand limits, not to build attack tools.

## Data
- I use only public datasets. I collected no new data and I did not monitor any real network.
- Project 1 uses NF-UNSW-NB15-v2, released by the University of Queensland (Sarhan, Layeghy and Portmann). Its record states "Permitted Re-Use with Commercial Use Restriction". I use it for non-commercial research and I cite it as the record asks. The data files are not in this repository. `data/README.md` says how to download them and `data/download.py` checks the download.
- According to the paper that describes the dataset, the traffic comes from a testbed with benign activity and synthetic attacks. I do not try to identify any person from the data.

## What the code does
- It works on tables of exported flow records. Sampling is simulated by choosing which rows to keep.
- It does not capture, craft or send packets, and it is not run against any real system.

## What this repository will not contain
- Tools to attack systems, craft packets or evade detectors on live networks.
- Exploits or malware.
- Instructions for attacking real systems.

## Project 3 (attacker budget)
- Everything stays at the feature-space level on public datasets. Attack examples are changed rows in a table, checked against rules that keep the row consistent. No traffic is produced.
- The threat model and the list of features an attacker may change are written down before any experiment.
- Results are reported as limits of detectors, with the defences that were tested.

## Limits of the claims
- Results come from one dataset and from simulated sampling of flow records. They have not been checked on live traffic. They are not enough to decide how to monitor a real network.
- Each report lists its limitations.

## Reporting problems
If you find a mistake or a misuse risk, please open an issue on the GitHub repository.