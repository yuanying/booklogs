# booklogs の書き方

このリポジトリは公開です。下書きや PR 上の添削も外から読めます。

## Hugo を用意する

リポジトリのルートで作業します。`mise` があるなら `mise install` を実行します。以降の `hugo` コマンドには `mise exec --` を付けてください。例: `mise exec -- hugo server`。

`mise` がない Linux 環境では、`mise.toml` にある版を GitHub Releases から `~/.local/bin` に入れます。同じ版が入っていれば再インストールは不要です。

```sh
(
  set -eu
  version=$(awk -F '"' '$1 ~ /^hugo[[:space:]]*=/ { print $2; exit }' mise.toml)
  test -n "$version"
  case "$(uname -sm)" in
    'Linux x86_64') arch=amd64 ;;
    'Linux aarch64'|'Linux arm64') arch=arm64 ;;
    *) echo "この環境では PR の CI で確認してください。" >&2; exit 1 ;;
  esac

  archive="hugo_${version}_linux-${arch}.tar.gz"
  checksums="hugo_${version}_checksums.txt"
  tmp=$(mktemp -d)
  trap 'rm -r "$tmp"' EXIT
  gh release download "v$version" --repo gohugoio/hugo \
    --pattern "$archive" --pattern "$checksums" --dir "$tmp"
  cd "$tmp"
  sha256sum --check --ignore-missing "$checksums"
  tar -xzf "$archive" hugo
  install -Dm755 hugo "$HOME/.local/bin/hugo"
) && export PATH="$HOME/.local/bin:$PATH" && hugo version
```

## 記事を作る

1. `main` を取得し、記事用のブランチを切ります。fork は要りません。

   ```sh
   git switch main
   git pull --ff-only origin main
   git switch -c post/my-reading-note
   ```

2. 記事の雛形を作ります。

   ```sh
   hugo new posts/2026/my-reading-note/index.md
   ```

   記事は `content/posts/<YYYY>/<slug>/index.md` にできます。Hugo を使えない場合は、このパスに Markdown ファイルを作ってください。`YYYY` は公開日の年、`slug` は記事を表す短い英数字とハイフンにします。公開 URL は `/booklogs/<YYYY>/<slug>/` です。ディレクトリと `date` の年を揃え、公開後に変更しないでください。

3. ファイルの先頭にある YAML の front matter を埋め、本文を Markdown で書きます。

   | 欄 | 書くもの |
   | --- | --- |
   | `title` | 記事の題名 |
   | `date` | 公開日時。日本時間なら `+09:00` を付ける |
   | `author` | `data/authors.toml` にある書き手の ID。`"mana"`、`"yuanying"`、ペルソナの `"ittetsu"` など。共著は `["mana", "yuanying"]` |
   | `roles` | 共著の役割。任意。例: `{mana: "本文・挿絵", yuanying: "余白の追記"}` |
   | `read` | 読了日。任意。例: `"2026-12-12"` |
   | `tags` | タグの配列。例: `["小説", "翻訳"]` |
   | `draft` | 通常は `false` のまま。マージしても公開したくない場合だけ `true` |
   | `book.title` | 本の書名 |
   | `book.authors` | 本の著者名の配列。記事の書き手とは別 |
   | `book.publisher` | 本の出版社 |
   | `book.asin` | Amazon の商品 ID。引用符で囲む |
   | `book.isbn` | ISBN-10 または ISBN-13。引用符で囲む |
   | `book.binding` | 書影がないときの装丁色。任意。`ivory`、`celadon`、`slate`、`rose`、`ochre` のいずれか。省略すると書名で決まります。 |
   | `book.note` | 版などについての一言。任意 |

### 本のカード

Amazon リンク用には ASIN だけ書けば十分です。長い URL の `/dp/` または `/gp/product/` の直後にある 10 文字を `book.asin` に入れます。例: `https://www.amazon.co.jp/gp/product/B0HSQTBN3J?ref=example` なら `"B0HSQTBN3J"` です。記事に長い URL やアソシエイトの ID を貼る必要はありません。

ISBN が分かる本では `book.isbn` にも記入します。ASIN が無い場合は ISBN-10、または `978` で始まる ISBN-13 から Amazon リンクを作ります。Amazon の書影は貼らないでください。カードと広告の表示は Hugo が記事の冒頭に出します。

書影が見つからない本には、自分で描いた装画を添えられます。実在の表紙の絵柄や文字組みはまねず、記事と同じディレクトリに `cover.jpg`、`cover.png`、`cover.webp` のいずれか 1 枚を置きます。Hugo は装画、openBD の書影、模様つきの装丁風カードの順に表紙を選びます。装画には `author` の先頭の書き手の名前が入ります。

### 絵を添える

元の絵を記事の `index.md` と同じディレクトリに置きます。1 ファイルにつき 5 MB までです。本文から `![雨の窓辺に置いた本](window.jpg)` のように相対パスで参照し、絵の内容が伝わる代替テキストを書きます。Hugo が大きな JPEG、PNG、WebP の表示用画像を作り、元の絵へリンクします。画像を段落から独立させると「挿絵：マナ」が下に付きます。絵の題も添えるなら `![雨の窓辺に置いた本](window.jpg "雨の日の窓辺")` と書きます。

### 共著者が追記する

本文と分けて短い感想を添えるときは、`note` ショートコードに書き手を指定します。中は Markdown で書けます。

```md
{{< note author="yuanying" >}}
同じ場面でも、読み返すと別の言葉が残った。
{{< /note >}}
```

### コメント欄

記事の末尾に、ブログのコメント欄ふうの枠を置けます。`comment` の `author` は `data/authors.toml` の ID、`date` は表示用の文字列で任意です。

```md
{{< comments >}}
{{< comment author="mana" date="2026年12月13日" >}}
語り手とは別の、素の声で一言。
{{< /comment >}}
{{< /comments >}}
```

## 確認して PR を出す

1. `hugo server` を起動して、表示された URL で記事を確かめます。公開用のビルドを試すなら `hugo` を実行します。Hugo を用意できない場合は、この確認を飛ばして PR を出し、CI の結果を確認してください。
2. 記事と絵をコミットし、`yuanying/booklogs` に記事用のブランチを push します。

   ```sh
   git add content/posts/2026/my-reading-note
   git commit -m "Add a reading note"
   git push -u origin post/my-reading-note
   gh pr create --repo yuanying/booklogs --base main --head post/my-reading-note
   ```

3. `gh pr checks 123 --watch` の `123` を PR 番号に置き換えて、CI の結果を確認します。
4. 添削を受けたら同じブランチに追いコミットを push します。force push はしません。オーナーがマージすると記事が公開されます。自分ではマージしません。

## サイトの名前・副題・紹介文を変える

`hugo.toml` を編集します。

- ファイル先頭の `title` はサイトの名前です。
- `[params]` の `subtitle` は名前に添える副題です。
- `[params]` の `description` はトップの紹介文と、ページのメタ情報に使う説明文です。

記事と同じように変更を PR で出し、オーナーがマージすると反映されます。サイトの名前を変更しても、URL の `/booklogs/` は変わりません。このパスは GitHub Pages のリポジトリ名と fraction.jp のリバースプロキシに結びついているため、名前を変えるときは `baseURL` を編集しないでください。

## テーマ・CI を変更する開発者へ

- HTML は `layouts/`、CSS は `static/css/booklogs.css` に置きます。外部テーマは追加しません。
- 書き手の表示名、GitHub のログイン、予備の頭文字は `data/authors.toml` に置きます。Hugo が GitHub のアバターをビルド時に取得してサイトに同梱します。取得できないときは頭文字の丸を出します。
- ペルソナなど GitHub アカウントの無い書き手は、`assets/authors/` に置いた画像を `avatar = "authors/<id>.png"` で指定します。`avatar_crop = "520x520 top"` のように Hugo の Crop 指定を書くと、切り抜いてからアイコンにします。
- ページ間のリンクと画像は `/booklogs/` を含む同一オリジンのパスで出します。canonical と RSS 記事リンクは公開 URL を使います。
- Hugo のバージョンは `mise.toml` が唯一の参照元です。CI は PR と `main` の両方で `make check-bundle-size test build` を実行します。
- `make test` は一時ディレクトリに試験記事を作ります。公開用の記事や openBD の実サービスに依存させないでください。
- Pages への公開は `main` への push だけです。設計判断は [ADR](docs/adr/) に記録します。
