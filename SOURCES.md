# Where the built-in prompts come from

`catalog.js` was compiled on 27 December 2026 from these public collections. Prompt text is unchanged apart from trimming and removing the surrounding documentation. Categories were assigned for this library. So were platforms: collections written for any assistant (Useful AI Prompts, Orca Prompt, Prompt Starter Pack) are tagged All / General, and the rest Claude.

| Source | Link | Licence |
|---|---|---|
| Anthropic | [Original prompt library](https://docs.anthropic.com/en/resources/prompt-library/library) (retired, read through the Internet Archive), [Claude Code prompt library](https://code.claude.com/docs/en/prompt-library), [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Published documentation, no open licence found. Check Anthropic's terms before redistributing. |
| Personal | Added by the owner of this library | n/a |
| Useful AI Prompts | https://github.com/aj-geddes/useful-ai-prompts | MIT, Copyright (c) 2025 AJ Geddes |
| Orca Prompt | https://github.com/Nethyric/Orca-Prompt | MIT, Copyright (c) 2026 Orca Prompt contributors |
| Prompt Starter Pack | https://github.com/HumanKaylee/prompt-starter-pack | MIT, Copyright (c) 2026 HumanKaylee |
| Claude Code Prompts | https://github.com/repowise-dev/claude-code-prompts | MIT, Copyright (c) 2026 Swati Ahuja |
| Paper Proofreading | https://github.com/LimHyungTae/awesome-claudecode-paper-proofreading | MIT, Copyright (c) 2026 Hyungtae Lim |
| prompts.chat | https://github.com/f/prompts.chat | CC0 1.0 (Claude: prompts that mention Claude. ChatGPT: the "I want you to act as" collection) |
| Google Gemini docs | [Image generation](https://ai.google.dev/gemini-api/docs/image-generation), [Prompting strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies) | Google. Its [site policies](https://developers.google.com/terms/site-policies) say developer documentation is largely CC BY 4.0, but these pages showed no licence notice when checked. |
| Awesome Nano Banana | https://github.com/ZeroLu/awesome-nanobanana-pro | MIT, Copyright (c) 2025 ZeroLu. Original creators are credited in each prompt's notes. |
| NotebookLM Slide Styles | https://github.com/serenakeyitan/awesome-notebookLM-prompts | MIT, Copyright (c) 2025 Serena |
| Awesome Gemini Prompts | https://github.com/langgptai/awesome-gemini-prompts | CC0 1.0 |
| Perplexity Prompts Guide | https://github.com/labeldekho/perplexity-prompts-guide | MIT, Copyright (c) 2026 labeldekho |
| Comet Task Prompts | https://github.com/09Catho/comet-task-prompt | MIT, Copyright (c) 2025 the comet-task-prompt author |
| IntelCue | https://github.com/IntelCue/competitive-intelligence-prompts | MIT, Copyright (c) 2026 IntelCue |
| Muse AI Templates | https://github.com/MuseAiBot/MuseAi-Templates | MIT, Copyright (c) 2026 MuseAiBot |
| Awesome Muse Connectors | https://github.com/Anil-matcha/awesome-muse-connectors | MIT, Copyright (c) 2026 Anil Chandra Naidu Matcha |
| Everything Muse | https://github.com/iamaanahmad/everything-muse | MIT, Copyright (c) 2026 everything-muse contributors |
| Super Video Prompt | https://github.com/megaartaiking-cmd/super-video-generation-prompt | MIT, Copyright (c) 2026 megaartaiking-cmd |
| Muse Tools | https://github.com/globalbob/muse_tools | MIT, Copyright (c) 2026 Brian Varner |
| job.ai | https://github.com/dhonitheja/job.ai | MIT, Copyright (c) 2026 Sai Teja Ragula |
| Original | Written for this library with Claude | n/a |
| YouTube Automation Playbook | https://github.com/aatef/youtube-automation-playbook | MIT, Copyright (c) 2026 Aatef Tasneem. Titles were changed. |
| Muse Hub | https://github.com/Atlas-Agents-Hub/muse-hub | MIT, Copyright (c) 2026 Muse AI Agent Presets contributors |
| NotebookLM Prompt Architect | https://github.com/arlinamid/notebooklm-browser-plugin | MIT, Copyright (c) 2026 János Rózsavölgyi (arlinamid). Templates credited to other people are left out. |
| Gemini Visual Gems | https://github.com/AIwork4me/awesome-gemini-visual-gems | MIT, Copyright (c) 2026 awesome-gemini-visual-gems |
| Perplexity Prompt Expander | https://github.com/expositions/perplexity-prompt-expander | MIT, Copyright (c) 2026 Nils Erich |
| Research Paper Writing | https://github.com/UW-CPAMI/research-paper-writing-skill | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), UW-CPAMI, with parts adapted from others as listed in its [notice](https://github.com/UW-CPAMI/research-paper-writing-skill/blob/main/NOTICE.md). Titles were shortened. |
| Meta Muse cookbook | https://github.com/meta-models/meta-oss-cookbook | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) |

Changes made: multi-step prompts were joined into one entry, line breaks were tidied, some titles were shortened, and `${name:default}` placeholders were rewritten as `[name: default]`. None of these sources endorse this library.

## Daily additions

`catalog-daily.js` grows every day through `.github/workflows/daily-prompts.yml`, which adds up to 10 prompts from these sources:

- Muse: Everything Muse, Awesome Muse Connectors, Muse Hub (each starter's fields are joined into one prompt)
- Perplexity: IntelCue, Perplexity Prompt Expander, Research Paper Writing (written for any assistant, Perplexity included)
- Gemini: NotebookLM Prompt Architect, Gemini Visual Gems
- Any platform: prompts.chat, YouTube Automation Playbook

They pass automatic filters but nobody reviews them first. To remove one for good, delete it from `catalog-daily.js` and add its id to `scripts/blocked.txt`.

## MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
