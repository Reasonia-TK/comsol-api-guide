# COMSOL v2027 API Guide

COMSOL Multiphysics v2027の公式マニュアルをローカルで検索し、Java Shellのコード作成と公式MCP経由のモデル操作を支援する非公式のエージェントスキルです。

## 導入

Codexではこのリポジトリをスキルディレクトリに配置します。既存の同名スキルがある場合は重複を避けてください。

~~~bash
git clone https://github.com/Reasonia-TK/comsol-api-guide.git ~/.agents/skills/comsol-api-guide
cd ~/.agents/skills/comsol-api-guide
~~~

## マニュアル検索

Python 3.9以上とSQLiteを使います。PDF抽出にはPopplerの pdftotext または pypdf が必要です。Windowsでは python3 を py -3 に置き換えられます。

~~~bash
python3 -m pip install pypdf
python3 scripts/manual.py setup
python3 scripts/manual.py status
python3 scripts/manual.py search getReal outersolnum --doc ProgrammingReferenceManual
python3 scripts/manual.py page COMSOL_ProgrammingReferenceManual.pdf 881
~~~

setup は公式CDNからv2027ビルド310の英語版3冊を初回取得します。PDFと検索DBはホームの .comsol-manual-v2027 に保存されます。取得後の検索はオフラインで動作します。日本語の質問では英語の専門用語も検索してください。追加資料を取り込む場合は、setup と build が検索対象を置換する点に注意してください。

- [検索・追加資料の取り込み](references/search.md)
- [公式MCPの接続方法](references/mcp.md)
- [API索引](references/api.md)
- [Java Shellの例と診断手順](references/recipes.md)

## エージェントへの依頼例

> $comsol-api-guide で getReal の外側解番号を公式マニュアルから調べ、出典ページとJava Shellの例を示してください。

マニュアル検索だけならCOMSOL本体は不要です。実モデルの操作には別途ライセンスと公式MCPの設定が必要です。公式PDF、モデル、検索DBは同梱しません。

## テスト

~~~bash
python3 -m unittest discover -s tests -v
~~~

一時フォルダ内のHTMLで検索を検証します。ネットワーク接続やCOMSOLの起動は不要です。
