# v2027 公式資料のローカル検索

スキルのルートから実行。別の作業場所では scripts/manual.py を絶対パスに置き換える。Python 3.9以上とSQLiteが必要。Windowsでは python3 の代わりに py -3 を使える。PDF抽出はPATH上のPoppler pdftotextを優先。未導入なら同じPython環境で python3 -m pip install pypdf を利用。検索だけならPDF抽出ツールは不要。

## 初回と保管先

- python3 scripts/manual.py status で書名と索引済みページ数を確認する。
- 初回の公式資料取得・索引化は python3 scripts/manual.py setup を実行。公式CDN https://cdn.comsol.com/doc/2027.0.0.310/ から英語版 COMSOL_ProgrammingReferenceManual.pdf、ApplicationProgrammingGuide.pdf、COMSOL_ReferenceManual.pdf を取得する。既存PDFは再利用。追加の専門モジュールや日本語版は下記 build で追加する。
- 既定はホームの .comsol-manual-v2027 内の pdf と index.sqlite。初期構築の目安はPDF約98 MiBとDB約48 MiBに加え作業領域。ホームに書けないときや版を分けるときは COMSOL_MANUAL_HOME に書き込み可能な絶対パスを指定し、以後も同じ場所を使う。データは実行端末に保持。スキル内に格納しない。
- setup と build は成功時に既存の検索対象を置換する。追加資料がある索引を setup で縮小しない。追加・更新時は取り込む全資料を指定。オフラインでは対象版を確認した手元のPDF・UTF-8 HTMLだけで build する。指定フォルダを再帰検索するので資料専用の場所を使う。

例（macOS/Linux）

```bash
python3 scripts/manual.py build "$HOME/.comsol-manual-v2027/pdf" "/path/to/v2027-docs"
```

## 検索と本文照合

```bash
python3 scripts/manual.py search "MCP Server" -n 3
python3 scripts/manual.py search getReal outersolnum --doc ProgrammingReferenceManual
python3 scripts/manual.py page COMSOL_ProgrammingReferenceManual.pdf 881
python3 scripts/manual.py search "heat flux" boundary
python3 scripts/manual.py search 熱流束
```

search は空白区切りの全語が同一ページに含まれる部分一致。引用符でフレーズ、--doc でパスの一部、-n で件数を指定。大小文字と全半角を正規化。SQLite FTS5 trigram が使えない環境では逐次検索。出力は前後の抜粋、PDFの物理ページ番号（1始まり）、参照先。HTMLは1ファイルを1ページとし page には 1 を指定。page で該当箇所と前後のページを確認し、必要な点だけ要約する。表、数式、段組みは原PDFでも確認。画像のみの文字のOCR、ページをまたぐ一致、翻訳検索は非対応。0件の場合は短い語や英訳で再試行し、APIが存在しないと断定しない。
