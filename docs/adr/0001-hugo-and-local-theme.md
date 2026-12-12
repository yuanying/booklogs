# 0001. Hugo と自作テーマで読書ブログを生成する

- Date: 2026-12-12
- Status: Accepted

## Context

マナとオーナーは、Markdown の感想と絵を Git で管理し、PR で添削した記事を公開する。読者には新しい記事の一覧、タグ、書き手別一覧、RSS が必要になる。表示用の絵を作る作業は、書き手に任せない。

## Decision

booklogs を Hugo で静的サイトに変換する。一覧、記事、タグ、書き手別一覧はリポジトリ内の自作テーマで表示する。RSS は Hugo が生成する。手元と CI で同じバージョンの Hugo を使う。

### 本 ADR で決定しないこと

- 見た目の詳細とテーマのクラス名。委譲先は booklogs のテーマ実装。

## Consequences

書き手は Markdown と画像を揃えればよく、公開環境にデータベースやアプリケーションサーバーは要らない。一方、Hugo のテンプレートと CSS はリポジトリで保守する。

## Alternatives Considered

- 外部テーマ。初回の実装は減るが、書き手の表示や本のカードに合わせるにはテーマの拡張点に依存する。booklogs が使う画面だけを自作する。

## Related ADRs

- Related: [ADR-0002 GitHub Pages とリバースプロキシで公開する](0002-pages-and-reverse-proxy.md)
- Related: [ADR-0004 記事と原寸の絵を同じページバンドルに置く](0004-post-and-image-bundles.md)

## References

- [Hugo「Content organization」](https://gohugo.io/content-management/page-bundles/)（ページとリソース、2026-12-12 確認）
- [Hugo「RSS templates」](https://gohugo.io/templates/rss/)（組み込みテンプレート、2026-12-12 に Hugo の出力で確認）
