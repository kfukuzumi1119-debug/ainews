# きょうのAIニュース：朝夕の更新ルーティンの手順

このリポジトリ（ainews）は https://ainews.hibitool.com/ のもと。データは `data/news.json`（ニュース）と `data/weekly.json`（週の解説）だけ。
`python build.py` で `docs/` に全ページができる。GitHub Pages が main の /docs を公開する。

## 読む人
**仕事でAIを使う人**（会社員・経営者・フリーランス）。エンジニアだけが分かる話より、ChatGPT・Gemini・Claude・Copilot などを仕事で使う人に関係のある話を優先する。

## 毎回（朝7時・夕方18時）やること
1. `git pull`
2. `data/news.json` を読み、すでに載っている id と url を確かめる（同じ発表を二重に載せない）
3. 前回から後に出た発表をさがす（下の「さがす所」）。1回で **3〜8件**を目安。大きな発表がなければ少なくてよい。0件ならデータは変えずに終わる
4. 1件ずつ、**公式ページを開いて中身を確かめてから**書く（下の「書き方」）
5. `updated` を今の日本時間（例 `2026-12-17T07:00`）にする
6. `python build.py` → エラーがないこと
7. `git add -A && git commit -m "ニュース追加 MM/DD 朝|夕 N件" && git push`

## さがす所（公式だけを出典にする）
- OpenAI: https://openai.com/news/ ・ ChatGPT リリースノート https://help.openai.com/en/articles/6825453-chatgpt-release-notes
- Google: https://blog.google/technology/ai/ ・ https://workspace.google.com/blog ・ https://deepmind.google/blog/
- Anthropic: https://www.anthropic.com/news ・ https://claude.com/resources/product-announcements
- Microsoft: https://blogs.microsoft.com/ ・ Microsoft 365 / Copilot のブログ
- GitHub: https://github.blog/changelog/
- Meta・Amazon(AWS)・Apple・NVIDIA・Perplexity・xAI・Mistral などの公式ブログやプレスリリース
- 日本: 政府（デジタル庁・経済産業省・総務省・個人情報保護委員会・文化庁）の発表、日本企業の公式プレスリリース（PR TIMES の企業本人の発表は可）。**日本の話題は1日1件以上入れられるとよい**
- 手がかりとして、ニュースサイト・まとめサイト・X で話題をさがしてよい。ただし**載せるのは公式発表で確かめられたものだけ**。うわさ・リーク・「関係者によると」は載せない

## 選ぶ基準
- 仕事のやり方が変わる話を優先：よく使われるAIサービスの新機能・料金やプランの変更・提供終了、新モデル、企業の導入事例、法律・規制・著作権・安全、セキュリティ事故
- 研究論文だけ・資金調達だけの話は、仕事への影響が大きいときだけ
- 宣伝色の強い小さな製品発表は載せない

## 書き方（news.json の1件）
```json
{
  "id": "会社-短い英語名-YYMM",           // 例 openai-gpt-6-3-astra-2612。英小文字・数字・ハイフンだけ。重複不可
  "date": "2026-12-11",                   // 公式の発表日
  "cat": "service | model | case | rules",// 新機能・サービス / AIモデル / 企業・導入事例 / ルール・安全
  "company": "OpenAI",
  "title": "…",                           // 35字くらいまで。何が起きたかが分かる日本語
  "summary": ["…", "…", "…"],             // 3文。1文目で「何が起きたか」。2〜3文目で中身・数字・対象
  "impact": "…",                          // 仕事への影響：何が変わるか・何をしておくとよいか（1〜2文）
  "who": "ChatGPT Plus・Pro・Business",   // 対象のプラン・地域。日本が対象外ならそう書く
  "src": "OpenAI 公式ブログ",
  "url": "https://…",                     // 公式ページの URL（まとめ記事の URL は不可）
  "checked": "2026-12-16",                // 公式ページを確かめた日
  "added": "2026-12-16",                  // 載せた日（夕方に載せたものも当日）
  "photo": "work"                         // 写真のキー。data/photos.json の photos の中から、話題に合うものを選ぶ（"use" に向く話題を書いてある）
}
```
- **自分の言葉で書く**。公式ページやニュース記事の文をそのまま写さない（翻訳の丸写しも不可）。かぎかっこの引用もしない
- やさしい日本語。専門用語は短く言いかえる（例：アーティファクト→Claudeで作った小さなツールやページ）
- 数字・プラン名・日付は公式ページのとおり。分からないことは書かない
- photo は必ず data/photos.json にあるキーにする（新しい写真は足さない）。同じ日に同じ写真が続かないようにする
- 「です・ます」で、あおらない（「衝撃」「ヤバい」などは使わない）

## 週の解説（毎週火曜の朝の回だけ）
前の週（月〜日）のニュースから大事なものを選び、`data/weekly.json` の先頭に1本足す。
- id は前の週の月曜の日付（例 `2026-12-14`）、from/to は月曜と日曜、date は書いた日
- title：その週の流れをひとことで。points：3行まとめ。lead：2文
- sections：3つ前後の見出しと段落（全体で1,500〜2,500字）。最後に「今週、仕事でやっておきたいこと」
- news：取り上げたニュースの id（news.json にあるもの）
- photo：data/photos.json のキー（その週の話題に合うもの）
- その週のニュースが少なくて解説が書けないときは、無理に出さない
