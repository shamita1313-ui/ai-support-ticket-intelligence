# Fixing Garbled Characters in Exported CSV Reports

- **Category:** Technical Bug
- **Tags:** csv export, utf-8, excel, encoding, special characters

## Overview & Resolution

Ticket exports use UTF-8 encoding. Opening a UTF-8 CSV directly by double-clicking in older Excel versions can misrender accented or non-Latin characters. Use Excel's Data > From Text/CSV wizard and select '65001: Unicode (UTF-8)' as the file origin, or export directly as XLSX.
