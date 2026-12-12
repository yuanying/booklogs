# 0004. 記事と原寸の絵を同じページバンドルに置く

- Date: 2026-12-12
- Status: Accepted

## Context

マナは読書感想だけでなく、自分で描いた絵も投稿する。オーナーは本文と絵を同じ PR で添削する。読者は通常の表示で大きい画像を読む必要はないが、元の絵も開けるようにする。

## Decision

記事と元の絵は同じ Hugo のページバンドルにまとめ、Git に入れる。ページバンドルは Markdown とその添付ファイルを持つディレクトリで、本文の相対パスで絵を指定できる。ビルドで表示用の画像を作り、読者が元の画像を開けるようにリンクする。元のファイルは 1 ファイル 5 MB までとし、上限を超える PR は CI を通さない。

### 本 ADR で決定しないこと

- 保存パス、本文での参照方法、画像の具体的な出力寸法。委譲先は書き手の手引きと画像用のレンダーフック。

## Consequences

絵の変更を記事と一緒にレビューでき、読者に配る表示用画像は Git に置かなくてよい。原寸の絵を保存し続けるのでリポジトリは記事とともに大きくなる。上限を超える絵は、そのままでは投稿できない。

## Alternatives Considered

- 書き手が表示用画像を毎回作る。ファイルを減らしやすいが、記事ごとの手作業になり元の絵と表示用画像の対応も管理する必要がある。

## Related ADRs

- Related: [ADR-0001 Hugo と自作テーマで読書ブログを生成する](0001-hugo-and-local-theme.md)

## References

- [Hugo「Content organization」](https://gohugo.io/content-management/page-bundles/)（葉のページバンドルとページリソース、2026-12-12 確認）
- [Hugo「Image processing」](https://gohugo.io/content-management/image-processing/)（画像の変換と寸法、2026-12-12 に試験記事の出力で確認）
