---
title: "More about the 4.0 release"
date: 2026-11-02
author: "ccbogel"
wordpress_id: 1666
wordpress_url: "https://qualcoder.wordpress.com/2026/11/02/more-about-the-4-0-release/"
wordpress_modified: "2026-11-01T23:20:24"
---

We have had one month with beta release followed now by one month with the 4.0 release. There have been 7,000 downloads, which is great. Mostly on Windows, followed by macOS and then Linux.

[![](/images/blog/1666/55d36e194f41-image.png)](/images/blog/1666/55d36e194f41-image.png)

Executable downloads 2nd November 2026

Three issues have arisen. For most people these will not be a concern and there are workarounds.

- **AI agent: The GPT-6 range of AI models from OpenAI no longer supports the temperature and top-p parameters, which leads to errors in AI agent conversations.** QualCoder currently defaults to GPT-5.6, which works fine. Please stay with this model for now.
- **macOS Merge projects fails with error message. “This is not a QualCoder project”** Solution 1: Install QualCoder 4.0 on Windows or Linux and do the project merge there. The merged project can then be used on macOS. Solution 2: Use the latest *in development* 4.1 software, which has fixed the issue.
- **Text documents containing emojis.** Code re-sizing causes the wrong text to be stored, and Code retrieval with text in context selected (surrounding text) will be incorrect. Recommendation – Remove all emojis from the text documents before importing (either manually or using online tools).

Regards fixing incorrectly store coded text segments – due to code re-sizing in emoji containing text documents:

- Unmark the code, then re-mark the code. But do not resize the coded segment.

- We have also added a Special Function in the 4.1 version to correct the coded text segment stored text.
