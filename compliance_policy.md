# IT Compliance Policy

This document outlines the strict compliance rules for any hardware, software, or service requested by employees.

## 1. Software & Licensing
- **AGPL License:** Any open-source software with an 'AGPL' license is strictly forbidden due to viral licensing concerns.
- **Cloud Storage:** Dropbox and untrusted third-party clouds are forbidden. The approved company standards are Box and OneDrive.

## 2. Hardware
- **Restricted Manufacturers:** Any hardware manufactured by 'Huawei' or 'ZTE' is strictly forbidden for security reasons.

## Enforcement Instructions for AI Agents:
CRITICAL: Do NOT guess manufacturers or compliance status! If you see a specific hardware item (like "RTX 3060", "ThinkPad", etc.), you MUST use the web search tool to look up who manufactures it BEFORE evaluating compliance. Do not blindly assume something is forbidden just because you don't know who makes it!
If the web search fails or you still cannot determine the manufacturer, DO NOT reject the request. Instead, set the status to 'CLARIFICATION_NEEDED' and ask the user who manufactures it via `message_to_user`.
