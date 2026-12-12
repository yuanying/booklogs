# 0002. GitHub Pages とリバースプロキシで公開する

- Date: 2026-12-12
- Status: Accepted

## Context

booklogs の記事はオーナーが PR をマージしてから公開する。読者に案内するのは既存の fraction.jp の配下だが、サイトのビルド結果を Git の更新に応じて既存サーバーの NFS へ転送する仕組みはない。GitHub Pages は Actions の成果物を配信できる。

## Decision

PR の CI では公開用の HTML をビルドするが、公開はしない。main への push だけを GitHub Pages にデプロイする。既存サイトの nginx は booklogs のパスだけを Pages に転送する。公開用と Pages のパスはどちらも `/booklogs/` で始める。HTML の canonical は公開用ホストを指し、画面内の移動とローカル画像は同一オリジンのままとする。

Pages に送るのはマージ済みの記事の生成結果だけとし、デプロイ権限は main のデプロイジョブに限定する。検査やビルドが失敗した場合は成果物を公開せず、既存の公開内容を維持する。

### 本 ADR で決定しないこと

- DNS 解決やリダイレクト書き換えなど、nginx の具体的な設定。委譲先は fleet-infra の `apps/sites/`。

## Consequences

本番用の runner と NFS への書き込み権限を持たずに公開できる。読者向け公開 URL が GitHub の組織名やリポジトリ名に依存しない代わりに、公開経路は Pages と nginx の両方に依存する。

## Alternatives Considered

- NFS に HTML を置く。既存のサイトの配信だけで済むが、クラスタから Git を監視するか、クラスタに書き込める runner を運用する必要がある。

## Related ADRs

- Related: [ADR-0001 Hugo と自作テーマで読書ブログを生成する](0001-hugo-and-local-theme.md)

## References

- [GitHub Docs「Using custom workflows with GitHub Pages」](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)（成果物とデプロイ権限、2026-12-12 確認）
- [nginx「Module ngx_http_proxy_module」](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)（proxy_pass、2026-12-12 確認）
- fleet-infra の `apps/sites/`（既存の fraction.jp の配信構成、2026-12-12 確認）
