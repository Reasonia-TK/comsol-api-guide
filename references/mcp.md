# 公式MCPの接続と操作

[公式セットアップ](https://www.comsol.com/support/learning-center/article/setting-up-the-comsol-mcp-server-to-integrate-ai-agents-168382) ｜ [Application Programming Guide](https://cdn.comsol.com/doc/2027.0.0.310/ApplicationProgrammingGuide.pdf#page=38)

## 接続を設定するとき

1. COMSOL Multiphysicsをクライアント・サーバーモードで起動し、DesktopからMPHサーバーへ初回接続して認証情報を保存する。パスワードをチャットや生成コードに含めない。
2. ローカルSTDIOを利用できるクライアントに公式ランチャーを登録する。実在するパスを確認。MPHサーバーのポートをMCPのHTTP URLとして扱わない。
   - Windowsの標準コマンドは C:\Program Files\COMSOL\COMSOLv2027\Multiphysics\bin\win64\comsolmcpserver.exe
   - macOSの標準コマンドは /Applications/COMSOLv2027/Multiphysics/bin/comsol
   - Linuxはインストール先の bin/comsol。macOSとLinuxでは引数欄に mcpserver を指定する。
3. MCP設定を反映し、クライアントで公開ツール一覧を再取得。ツールが見えなければ実行ホスト・STDIO対応・パス・引数を確認。起動済みでも接続できなければMPHサーバーと初回ログインを確認。

## 実行時

公開ツールの説明と入力スキーマからJava Shell実行手段を選ぶ。ツール名、引数名、暗黙の model 変数や呼び出し間の変数保持を仮定しない。専用の状態照会ツールがあれば先に使う。次の読み取りで版と候補タグを照合する。

```java
System.out.println(com.comsol.model.util.ModelUtil.getComsolVersion());
System.out.println(java.util.Arrays.toString(com.comsol.model.util.ModelUtil.tags()));
```

空なら新規作成依頼か読込失敗かを区別。複数ならラベル・構成で対象を絞る。実行版とファイル保存版を区別。Javaファイルから移植する場合は main、起動・接続・切断、System.exit を除き、必要な型を完全修飾する。共有サーバーを停止・初期化しない。

各操作後に返答と状態を確認。タイムアウト時は計算中か、作成済みか、ファイルが既にあるか確認してから再試行。実行結果が不明な作成・保存・計算を重複送信しない。保存先はMPH側とクライアント側のどちらから見えるか確認する。
