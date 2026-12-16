<h1 align="center">Corpus</h1>

# 1. Purpose

A small, synthetic knowledge base about **Kestrel Bio**, a fictional research company. It is written so that facts connect across files: a person leads a team, the team is based at a site, the site is in a city. That makes it a fair test of multi-hop retrieval.

# 2. Contents

| File | Entities | Relations it states |
| --- | --- | --- |
| `01_sites.md` | North Campus, Riverside Lab, Summit Office | `located_in` |
| `02_teams.md` | Four teams | `based_at` |
| `03_people.md` | Nine people | `leads`, `member_of` |
| `04_projects.md` | Four projects | `run_by`, `uses`, `depends_on`, `partners_on` |
| `05_instruments.md` | Vireo Scanner, Helix Sequencer | `made_by` |
| `06_partners.md` | Two suppliers, a hospital, a clinic | `headquartered_in`, `located_in` |

Each section also has descriptive sentences (dates, counts, what a project studies) that are not graph edges. The descriptive questions test those.

# 3. Notes

All names, places and numbers are invented for this demo. Blockquote lines (`>`) are not indexed.
