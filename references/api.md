# 目的別 Java API 索引

v2027の公式JavaDoc。表はローカル検索用。下のリンクから署名を確認し、機能固有の設定は同版ヘルプと照合する。
リンクが開けない場合は同梱の Programming Reference Manual を検索する。

|作業|参照ページ|調べる操作と注意点|
|---|---|---|
|接続・読込|util/ModelUtil.html|connect、tags、model、load、create、disconnect。load と loadOnServer のパス解釈を確認|
|保存と構成|Model.html|component、param、study、result、save。サーバーとクライアントの保存先を区別|
|パラメータ|ParamBase.html|varnames、get、set、evaluate、evaluateUnit。入力式と評価値を分ける|
|形状|GeomSequence.html|feature、run。途中までの構築か最終形状かを確認|
|領域・境界|Selection.html|entities(int)、set。選択の種類と次元を検証|
|材料・物理|Model.html から component の戻り型へ|material、physics の戻り型から機能・物性グループをたどる|
|メッシュ|MeshSequence.html|run。対象領域と自動生成・ユーザー定義の違いを確認|
|計算|Study.html|run。既存のソルバー構成を維持する必要があれば runNoGen の前提を調べる|
|評価|NumericalFeature.html|getReal、getImag。列方向と外側解番号の指定を確認|
|画像・表|Model.html の result() から参照|export、table。出力ノードの型と保存先を確認|

## 文字列で指定する設定の確認

JavaDocで set(String, String) が見つかっても、特定の文字列を受け付ける保証はない。Programming Reference Manual の該当機能表、物理モジュールのヘルプ、同版のJavaエクスポートで次を照合する。

- 作成する機能の type と任意のインスタンスタグ
- 対象空間次元、入力がスカラー・配列・テンソルのどれか、単位
- 設定を有効化するモードや親ノード、必要なモジュール

例として熱流束を与える場合、総電力 W と面熱流束 W/m² を区別し、符号規約、2Dの面外厚さ、対象面積を確認する。GUIで該当設定だけを変更して前後のJava出力を比較すると、必要なキーを絞り込める。

## v2027 型別リンク

- [ModelUtil](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/util/ModelUtil.html)
- [Model](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/Model.html)
- [ModelNode](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/ModelNode.html)
- [ParamBase](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/ParamBase.html)
- [GeomSequence](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/GeomSequence.html)
- [Selection](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/Selection.html)
- [Material](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/Material.html)
- [Physics](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/physics/Physics.html)
- [PhysicsFeature](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/physics/PhysicsFeature.html)
- [PropFeature](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/PropFeature.html)
- [MeshSequence](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/MeshSequence.html)
- [Study](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/Study.html)
- [Results](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/Results.html)
- [NumericalFeature](https://doc.comsol.com/v2027/doc/com.comsol.help.comsol/api/com/comsol/model/NumericalFeature.html)

PhysicsFeature のプロパティ操作は ParameterEntity から継承する。PropFeature へのキャストは避ける。Study.runNoGen() は既存ソルバー列を再生成せずに実行する。モデル変更時はその列が依然有効か確認する。
