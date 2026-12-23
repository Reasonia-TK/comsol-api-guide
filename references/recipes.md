# Java 断片と確認手順

v2027のJava Shell用。接続済みを前提とする。各例のタグ変数とパスは呼び出し元が実モデルから指定する。

## 読み取り専用の棚卸し

```java
System.out.println(com.comsol.model.util.ModelUtil.getComsolVersion());
for (String t : com.comsol.model.util.ModelUtil.tags()) {
    com.comsol.model.Model m = com.comsol.model.util.ModelUtil.model(t);
    System.out.println(t + " " + m.label());
    for (String c : m.component().tags()) {
        System.out.println(c + " physics=" +
            java.util.Arrays.toString(m.component(c).physics().tags()));
    }
    System.out.println(java.util.Arrays.toString(m.study().tags()));
}
```

空なら接続先と読込状態を確認。複数なら対象を特定してから com.comsol.model.Model model = com.comsol.model.util.ModelUtil.model(targetTag); とする。

## 寸法変更から保存まで

既存の長さパラメータ String key、単一の形状とメッシュを使う例。各タグと出力先は String。save の IOException を処理する。変更前に作業用コピーを開き、元の入力式を記録する。

```java
if (!java.util.Arrays.asList(model.param().varnames()).contains(key))
    throw new IllegalArgumentException(key);
String before = model.param().get(key);
model.param().set(key, "2[mm]");
System.out.println(before + " -> " + model.param().get(key));
model.component(compTag).geom(geomTag).run();
```

ここで停止し、形状と選択を確認する。3Dの面は次元2、2Dの辺は次元1。名前付き選択でも空集合や意図しない面への変化があり得る。個数と面積・位置を照合後に続ける。

```java
model.component(compTag).mesh(meshTag).run();
model.study(studyTag).run();
model.save(newAbsolutePath);
```

失敗したら変更済みのメモリ状態を成功扱いせず、失敗段階を記録。パラメータを戻すだけでは元の解は復元されない。

## 数値評価とスイープ

既存評価ノードのデータセット、式、選択、時間・周波数・外側パラメータ、単位を確認する。

```java
double[][] values = model.result().numerical(evalTag).getReal();
for (double[] row : values)
    System.out.println(java.util.Arrays.toString(row));
```

配列の先頭を最大値と決めつけない。既知の1条件とGUIの表を比較して行列の意味を確認。複素数では実部と振幅を区別する。CSVには条件、解番号、式、単位、値、成否を残し、失敗時に前回値を転記しない。

## 診断順序

- コンパイルエラーなら最初のエラー行で受け手の型とオーバーロードを照合。
- Unknown feature なら親ノード配下のタグと作成順序、Unknown property なら機能の型・モード・版を照合。
- 空の評価結果なら解の存在、データセット、選択次元、評価式の定義域を順に確認。
- 非収束なら単位、拘束不足、初期値、材料の適用範囲、メッシュを確認。許容誤差の緩和だけで解決扱いにしない。

## 新規作成の最小例

作成依頼時のみ、GuideDemo が未使用と確認した後に実行する。単位付きパラメータを一つ持つ空モデルで、求解はしない。

```java
{
    com.comsol.model.Model demo = com.comsol.model.util.ModelUtil.create("GuideDemo");
    demo.param().set("width_demo", "50[mm]");
    System.out.println(demo.param().get("width_demo"));
}
```

## Unknown property を書き込み前に調べる

既存の物理フィーチャーに対して実行。model は上記の対象モデル。compTag、physTag、featureTag、key は実在するタグと調査対象のキーを表す String。別のShell呼び出しでは必要な変数を再取得する。

```java
{
    com.comsol.model.physics.PhysicsFeature node =
        model.component(compTag).physics(physTag).feature(featureTag);
    System.out.println(java.util.Arrays.toString(node.properties()));
    if (node.hasProperty(key)) {
        System.out.println(node.getValueType(key));
        System.out.println(java.util.Arrays.toString(node.getAllowedPropertyValues(key)));
    }
}
```

列挙値が取得できなくても任意入力可能とは限らない。物理モジュールのヘルプでモード、単位、形状、選択次元を照合する。

## パラメトリック解析の確認

外側解が複数ある場合、getReal() だけで全条件を集計しない。対象データセットの外側解とパラメータ対応を確認し、1始まりの outerIndex を指定して model.result().numerical(evalTag).getReal(outerIndex) を取得する。時間・周波数などの内側解と区別。再計算前後の条件、メッシュ、解の対応を記録する。
