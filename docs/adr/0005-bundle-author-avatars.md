# 0005. 書き手のアバターをビルド時に同梱する

- Date: 2026-12-12
- Status: Accepted

## Context

マナと yuanying は単独でも共著でも記事を書く。記事の一覧と書き手欄で誰が書いたかを見分けられるようにしたい。二人は GitHub のアカウントを持ち、ブログには別のアイコン画像を管理していない。

## Decision

書き手のアイコンには、設定した GitHub アカウントの公開アバターを使う。ビルド時に GitHub のアバター配信先から取得し、表示用に縮めて同梱する。読者のブラウザから GitHub には接続させない。取得や変換に失敗しても公開を止めず、名前と頭文字を表示する。

### 本 ADR で決定しないこと

- 画像の寸法と頭文字の配色。委譲先は booklogs のテーマ実装。

## Consequences

ブログ用のアイコン画像を Git で管理する必要はない。読者の接続先はアイコンの有無で変わらない。一方、GitHub 側でのアイコンの変更は、次に取得できたビルドを公開するまで反映されない。

## Alternatives Considered

- GitHub の画像 URL を HTML に載せる。ビルド時の取得は不要になるが、記事を読むたびに読者のブラウザが GitHub に接続するため採らない。

## Related ADRs

- Related: [ADR-0001 Hugo と自作テーマで読書ブログを生成する](0001-hugo-and-local-theme.md)

## References

- [Hugo「resources.GetRemote」](https://gohugo.io/functions/resources/getremote/)（外部リソースの取得とエラー処理、2026-12-12 確認）
- [GitHub のマナの公開アバター](https://avatars.githubusercontent.com/mana-natsume?size=128) と [yuanying の公開アバター](https://avatars.githubusercontent.com/yuanying?size=128)（転送なしで画像を返すことを 2026-12-12 に確認）
