# 0003. アソシエイトリンクと openBD の書影を本のカードに出す

- Date: 2026-12-12
- Status: Accepted

## Context

感想には対象の版が分かる本の情報と、Amazon.co.jp の購入リンクを添える。Kindle 版のように ISBN を持たず、Amazon の商品 ID である ASIN だけで特定する版もある。Amazon の商品画像には利用と保存の条件があり、openBD の書影はすべての本を収録しているわけではない。

## Decision

カードには書名、著者、出版社を出す。Amazon へのリンクは ASIN とサイトのアソシエイト ID だけで組み立てる。ASIN が無ければ、同じ版の識別子に変換できる場合に限り ISBN を使う。書き手が記事に装画を添えた場合は、書影より優先し、装画であることと書き手の名前を明記する。装画が無い場合は ISBN だけを openBD に送り、openBD が提供する書影 URL があれば画像を表示する。未収録、取得失敗、または許可した提供元以外の URL が返った場合は、書名と著者を組んだ模様つきの装丁風カードを表示する。Amazon の画像 URL を推測したり商品ページから取得したりしない。openBD のデータは本の紹介だけに使い、削除要請があれば公開ページから取り除く。

本のカードを載せる記事の冒頭に広告の表示を置く。全ページのフッタに Amazon アソシエイトとしての表示を置く。

openBD を唯一の書影の取得元とする方針は、オーナーが Amazon Creators API の利用条件を満たすまでとする。切り替え後は Amazon の書影を保存せず、URL が有効な間だけ表示できるよう日次でビルドする。更新結果が期限内に届かないときは書影を表示しない。

### 本 ADR で決定しないこと

- ISBN の変換方法と記事の front matter の書き方。委譲先は書き手の手引きと本のカード実装。
- Creators API の認証と日次ビルドの実装。委譲先は booklogs の公開設定を管理するオーナー。

## Consequences

書き手は長い Amazon URL や書影ファイルを管理せずに済む。openBD に無い本にも同じ情報を出せる一方、すべてのカードに既製の書影が付くわけではない。書影を表示する場合、読者のブラウザは openBD の配信先に接続する。

## Alternatives Considered

- Amazon の画像 URL を直接組み立てる。Creators API の利用条件を満たす代わりにはならないため採らない。

## Related ADRs

なし。

## References

- [Amazon Associates Program Policies「Associates Program IP License」](https://affiliate.amazon.co.jp/help/operating/policies)（画像と URL の保存条件、2026-12-12 確認）
- [Amazon Associates Program Operating Agreement「Identifying Yourself as an Associate」](https://affiliate.amazon.co.jp/help/operating/agreement)（サイトでの開示、2026-12-12 確認）
- [Amazon Creators API Documentation「Prerequisites」](https://affiliate-program.amazon.com/creatorsapi/docs/en-us/introduction)（直近 30 日に適格販売 10 件、2026-12-12 確認）
- [openBD API 利用規約](https://openbd.jp/terms/)（データの用途と削除要請、2026-12-12 確認）
- [openBD「代替書誌情報の提供開始について」](https://openbd.jp/news/20230829.html)（書影の収録範囲、2026-12-12 確認）
- [消費者庁「令和5年10月1日からステルスマーケティングは景品表示法違反となります」](https://www.caa.go.jp/policies/policy/representation/fair_labeling/stealth_marketing/)（広告の判別、2026-12-12 確認）
