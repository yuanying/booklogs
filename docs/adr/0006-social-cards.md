# 0006. 共有用のカード画像と説明文を記事ごとに生成する

- Date: 2026-12-13
- Status: Accepted

## Context

読書記録を X で共有するとき、リンクを開く前に何の本を誰が読んだか伝えたい。これまで HTML の説明文は全ページで同じサイト紹介だった。装画も書影もない本の表紙は HTML と CSS で組んでいるため、共有用の画像として指定できない。

## Decision

HTML の各ページに Open Graph のメタ情報を付け、X には大きな画像を使うカード（`summary_large_image`）を指定する。サイトや書き手の X アカウントは載せない。ページには canonical と同じ公開 URL を、画像にも公開先の絶対 URL を指定する。画像には寸法と代替テキストを添える。

Hugo がビルド時に 1200×630 ピクセルの画像を作る。記事には書名、記事の題、書き手を組み、ページバンドルに装画があれば絵も載せる。日本語の題は空白のないところでも折り返し、枠に収まらないときは末尾を「…」で省略する。記事以外のページはサイト名と副題を組んだ共通の画像を使う。外部の画像生成サービスや、Amazon、openBD の書影は使わない。

サイトの見出しに使う「しっぽり明朝」の書体ファイルを、ライセンス文とともにテーマの素材としてリポジトリに置く。記事の添付ファイルではないため、ページバンドルの 5 MB 制限の対象にはしない。ビルドのたびに書体を取得せず、記事に新しい漢字が出るたびに字形を足さなくて済むよう、収録する字形を絞らない。

HTML と共有用の説明文には同じ文を使う。記事では書き手が指定した `description` を優先する。空欄なら本文の最初の段落を装飾のないテキストにし、120 字を超えるときはそこで切って「…」を添える。記事以外のページと本文に段落がない場合はサイトの紹介文を使う。

### 本 ADR で決定しないこと

- 文字の大きさや装画の配置。委譲先は自作テーマの共有用カードのテンプレート。
- 記事の中に表示する本のカードと書影の扱い。委譲先は本のカードを扱う ADR-0003。

## Consequences

書き手は共有用の画像を別に用意しなくてよい。手元と CI では同じ書体で画像を作れる。一方、書体の分だけリポジトリが大きくなり、記事ごとに生成する画像の分だけ公開物も増える。冒頭で本の結末に触れる記事では、書き手が紹介文を用意しないと共有先でもその部分が読める。

## Alternatives Considered

- 全ページに共通の画像を 1 枚だけ使う。記事の書名や装画でリンクを見分けられない。
- 画像を指定しない。装画のない記事にも大きな画像で書名と書き手を示すという目的を満たさない。
- ビルド時に書体をダウンロードする。リポジトリは小さくなるが、外部との通信を止めているテストでも同じ画像を生成するには、別途書体を用意する必要がある。

## Related ADRs

- Related: [ADR-0001 Hugo と自作テーマで読書ブログを生成する](0001-hugo-and-local-theme.md)
- Related: [ADR-0002 GitHub Pages とリバースプロキシで公開する](0002-pages-and-reverse-proxy.md)
- Related: [ADR-0003 アソシエイトリンクと openBD の書影を本のカードに出す](0003-book-links-and-covers.md)
- Related: [ADR-0004 記事と原寸の絵を同じページバンドルに置く](0004-post-and-image-bundles.md)

## References

- [The Open Graph protocol「Basic Metadata」「Structured Properties」](https://ogp.me/)（公開 URL、画像と代替テキスト、2026-12-13 確認）
- [Hugo「Twitter Cards テンプレート」](https://github.com/gohugoio/hugo/blob/v0.172.1/tpl/tplimpl/embedded/templates/_partials/twitter_cards.html)（画像付きカードの指定、2026-12-13 確認）
- [Hugo「images.Text」](https://gohugo.io/functions/images/text/) と [textFilter.Draw](https://github.com/gohugoio/hugo/blob/v0.172.1/resources/images/text.go)（書体と空白での折り返し、2026-12-13 確認）
- [Google Fonts「Shippori Mincho」](https://github.com/google/fonts/tree/d0b2d1307ad5d6b579d627a6e5abd25952484b96/ofl/shipporimincho)（SemiBold と SIL Open Font License 1.1、2026-12-13 確認）
- [従来の共通テンプレートの head](https://github.com/yuanying/booklogs/blob/69f78b49dedbca7377e8233f1a69b55ed0070a30/layouts/baseof.html)、[本の表紙のテンプレート](../../layouts/_partials/book/cover.html)、[テーマの書体と装丁](../../static/css/booklogs.css)（2026-12-13 確認）
- [ページバンドルの容量検査](../../scripts/check-bundle-size.py) と [SiteTest.setUpClass](../../tests/test_site.py)（検査対象とテスト時の通信制限、2026-12-13 確認）
