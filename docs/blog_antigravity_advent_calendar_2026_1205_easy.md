# 自販機デモの先へ：設計図1つで「壊れないコード」を AI に作らせる — MDE × Lean 4 × Antigravity 入門

この記事は **Antigravity Advent Calendar 2026** の 12/5 担当記事です。

> **前提知識（あわせて読みたい前回記事）**
> 本記事は、先日書いた以下の記事の続編・発展編にあたります。「そもそも Lean 4 や形式検証って何？」「テストカバレッジ 100% なのに仕様漏れが起きるってどういうこと？」という方は、まずこちらを読んでいただくとイメージが掴みやすいです。
> - 記事：[テストカバレッジ100%でも防げない仕様漏れを「Lean 4」で見つけて直す — 自動販売機 TDD × 形式検証デモ](https://shu-kob.hateblo.jp/entry/tdd-lean4-vending-machine)
> - ソースコード：[shu-kob/vending-machine-lean-tdd](https://github.com/shu-kob/vending-machine-lean-tdd)

---

## はじめに：前回の「自動販売機デモ」で残ったちょっとしたモヤモヤ

前回の [自動販売機 TDD × Lean 4 の記事](https://shu-kob.hateblo.jp/entry/tdd-lean4-vending-machine) では、次のような体験をしました。

1. Python で自動販売機を作り、単体テストは **全件パス・カバレッジ 100%** になった
2. ところが Lean 4 で形式検証してみると、**「釣り銭在庫が足りないのに売ってしまう（お釣りがマイナスになる）」** という仕様漏れが一発で見つかった
3. ルールを修正して、Lean 4 でも Python でも両方 Green（安全）になった

とても強力な体験だった一方で、振り返ってみると **1つ大きな課題（モヤモヤ）** が残っていました。

それは、**「Lean 4 のモデルと、Python の実装コードを『別々に手書きで直していた』こと」** です。

前回の記事でも、釣り銭チェックを足すときに次の **2箇所** をそれぞれ修正しました。

- Lean 4 側：`lean/VendingMachineV2.lean` に `s.changePool >= Int.ofNat (s.balance - price)` を追加
- Python 側：`python/vending_machine.py` に `if self.change_pool < change:` を追加

これ、開発が進むと何が起きそうでしょうか？

- 「Lean 4 は直して証明も通ったのに、**Python に反映し忘れた**」
- 「AI に Vibe Coding で Python をいじらせたら、**Lean 4 の仕様と微妙にズレたコードになってしまった**」

せっかく数学的に「壊れない」と証明しても、**設計書（Lean 4）と本番コード（Python）がズレてしまったら台無し**ですよね。

---

## 解決策：「設計図を1つだけ書く（MDE）」＋「通るまで AI に直させる（閉ループ）」

この「設計と実装のズレ」や「AI のやりっぱなし」を解決する考え方として、近年 **Formal-Method-Guided Vibe Coding（形式手法に導かれたバイブコーディング）** というアプローチが提唱されています。

> 参考論文：*Formal-Method-Guided Vibe Coding: Closing the Verification Loop on AI-Generated Safety-Critical Software Through Model-Driven Engineering*

英語だと少し仰々しく見えますが、やっていることは **たった2つのシンプルな工夫** です。前回の自動販売機を思い浮かべながら噛み砕いてみます。

### 工夫①：MDE（モデル駆動工学）＝「設計図1つから全部自動生成する」

**MDE（Model-Driven Engineering）** とは、いきなり Python や Lean 4 のコードをバラバラに書くのではなく、**「システムの状態とルールを書いた設計図（モデル）」を1つだけ作り、そこから必要なものをぜんぶ自動生成する** やり方です。

自動販売機の例で言い換えると、こんなイメージです。

- **前回のやり方（手書き同期）**
  - 「お金を入れる・買う・お釣りを出す」のルールを、Lean 4 と Python の **2箇所に手で書く** → ズレる危険がある
- **今回のやり方（MDE）**
  - ルールを `model/*.json` という **たった1つの設計図（Single Source of Truth）** に書く
  - 変換スクリプトをポンと叩くと、**Lean 4 の検証コード・Python の実装コード・状態遷移図（Mermaid）の3つが同時に自動生成される**

これなら、「Lean 4 だけ直して Python を直し忘れる」という事故が **仕組み上そもそも起きなくなります**。

### 工夫②：開ループ → 閉ループ ＝「検算に通るまで AI が自動でやり直す」

もう1つのキーワードが **「開ループ（Open-loop）」** と **「閉ループ（Closed-loop）」** です。

- **普通の Vibe Coding（開ループ＝投げっぱなし）**
  1. AI に「作って」と頼む
  2. コードが出てくる
  3. テストがいくつか通ったので「ヨシ！」と完了にする
  - 👉 自動販売機で「普通の購入テスト」だけ通って、釣り銭不足のバグに気づかないまま出荷してしまう状態です。

- **今回のやり方（閉ループ＝自動検算つき）**
  1. AI（Antigravity）が **設計図（JSON）** を書く・直す
  2. 変換器が **Lean 4 / Python / 図** を一斉に自動生成する
  3. **Lean 4 コンパイラ** が「あり得る全パターンで絶対に壊れないか？」を数学的にチェックする
  4. もし穴があれば **エラー（反例）が返り、Antigravity が自動で設計図を直して 1 に戻る**
  5. Lean 4 が Green（完全証明）になったら完了！

```mermaid
flowchart LR
    DSL["① 単一の設計図 (model/*.json)"] --> Trans["② 自動生成 (mde/codegen.py)"]
    Trans --> Lean["Lean 4 検証コード"]
    Trans --> Py["Python 実装コード"]
    Trans --> Chart["Mermaid 状態遷移図"]
    Lean --> Verifier{"③ Lean 4 で自動検算"}
    Verifier -- "NG（穴あり）" --> Fix["④ Antigravity が設計図を自動修正"]
    Fix --> DSL
    Verifier -- "OK（完全証明）" --> Release["⑤ ズレのない検証済み実装が完成！"]
```

「AI の爆速な生成力」と「Lean 4 の容赦ない数学チェック」を、**MDE（単一の設計図）でガッチリ繋いでループにしたもの**——これが今回の全体像です。

---

## 実践してみた：今回は「複線の踏切制御システム」で実験

前回の自動販売機と同じく、誰でも危なさがピンとくる身近な題材として、今回は **踏切制御システム（Railway Crossing）** を作ってみました。

踏切で「絶対に破ってはいけない2つのルール（安全不変条件）」は次の通りです。

1. **衝突防止（`no_collision`）**：近づいている列車が1本でもいるなら（`trains_approaching > 0`）、遮断機は必ず閉じている（`gate_closed = true`）
2. **警報先行（`alarm_precedes_gate`）**：遮断機が閉じているなら（`gate_closed = true`）、警報器は必ず鳴っている（`alarm_on = true`）

自販機でいう「お金や釣り銭在庫がマイナスになってはいけない」と同じ、システムの命綱になる約束です。

今回のサンプルコードやモデル定義・MDE 変換器はすべて以下のリポジトリで公開しています。手元でそのまま再現できるので、あわせてご覧ください。
- GitHub: [shu-kob/mde-lean4-vibe-coding](https://github.com/shu-kob/mde-lean4-vibe-coding)

---

## ステップ 1（V1）：テスト 100% なのに「複線で衝突するバグ」が潜む

まず最初の設計図（`model/crossing_v1.json`）に、うっかりやりがちなミスを入れてみました。

> 「列車が通過したら（`train_leave`）、遮断機を開けて警報器を止める」

一見、何もおかしくなさそうですよね。状態遷移図も自動生成するとこうなります。

```mermaid
stateDiagram-v2
    [*] --> Clear : init (trains=0, alarm=false, gate=false)
    Clear --> Active : train_approach [trains := trains + 1, alarm=true, gate=true]
    Active --> Active : train_approach [trains := trains + 1]
    Active --> Clear : train_leave [BUG(V1): unconditionally opens gate!]
    Clear --> Clear : manual_reset [trains == 0]
```

### 1. Python の単体テストは「全件パス・カバレッジ 100%」

設計図から自動生成した `python/generated_crossing.py` に対し、「列車が1本近づく → 通過する」「列車がいないときにリセットする」などのテストを実行します。

```text
python/test_crossing.py::test_initial_state_is_safe PASSED               [ 20%]
python/test_crossing.py::test_single_train_approach_and_leave PASSED     [ 40%]
python/test_crossing.py::test_train_leave_when_no_train_is_noop PASSED   [ 60%]
python/test_crossing.py::test_manual_reset_when_clear PASSED             [ 80%]
python/test_crossing.py::test_manual_reset_ignored_while_train_present PASSED [100%]

Name                          Stmts   Miss  Cover   Missing
-----------------------------------------------------------
python/__init__.py                0      0   100%
python/generated_crossing.py     32      0   100%
python/test_crossing.py          39      0   100%
-----------------------------------------------------------
TOTAL                            71      0   100%
============================== 5 passed in 0.06s ===============================
```

自販機の第1幕とまったく同じです。**テスト全パス・カバレッジ 100%** なので、普通の Vibe Coding（開ループ）ならここで完了にしてしまうかもしれません。

### 2. 同じ設計図から生成した Lean 4 にかけると一発 NG（Red）！

ところが、同じ設計図から同時生成された `lean/GeneratedCrossingV1.lean` を Lean 4 でチェックすると、即座にエラーで止まります。

```bash
lean lean/GeneratedCrossingV1.lean
```

```text
Command exited with code 1.

lean/GeneratedCrossingV1.lean:76:6: error: unsolved goals
case train_leave.isTrue.left
s : State
h1 : s.gate_closed = true
h2 : s.alarm_on = true
h✝ : 0 < s.trains_approaching
h_pos : 0 < s.trains_approaching - 1
⊢ False
```

このエラーをやさしい日本語に訳すと、こうなります。

- `0 < s.trains_approaching - 1` ＝ **列車がまだ2本以上いる（複線で上下線がすれ違っている）**
- なのに、1本目が通過した瞬間に無条件で遮断機を開けてしまうせいで、**2本目の列車が来ているのに踏切が開いて衝突する（`⊢ False`）！**

自販機で「釣り銭 200 円しかないのに 500 円入れられたら破綻する」と見抜いたのと同じように、Lean 4 が **人間がテストに書き忘れた複線のエッジケース** を決定論的に突き止めてくれました。

---

## ステップ 2（V2）：直すのは「設計図の1箇所だけ」→ 全部自動で Green！

ここが前回の自販機デモからの一番の進化ポイントです。

前回の自販機では Lean 4 と Python の2ファイルを別々に直しましたが、今回は **設計図（`model/crossing_v2.json`）を1箇所直すだけ** です。

> 修正内容：「**最後の1本（`trains_approaching == 1`）** が通過したときだけ遮断機と警報器を解除する。まだ別の列車がいるなら閉じたままにする」

```diff
        "updates": {
          "trains_approaching": {
            "lean": "s.trains_approaching - 1",
            "py": "self.trains_approaching - 1"
          },
          "alarm_on": {
-          "lean": "false",
-          "py": "False"
+          "lean": "if s.trains_approaching == 1 then false else true",
+          "py": "False if self.trains_approaching == 1 else True"
          },
          "gate_closed": {
-          "lean": "false",
-          "py": "False"
+          "lean": "if s.trains_approaching == 1 then false else true",
+          "py": "False if self.trains_approaching == 1 else True"
          }
        }
```

あとは `mde/codegen.py` を1回実行するだけ。Lean 4 も Python も Mermaid 図も、全部自動で最新のルールに揃います。

```mermaid
stateDiagram-v2
    [*] --> Clear : init (trains=0, alarm=false, gate=false)
    Clear --> Active : train_approach [trains := trains + 1, alarm=true, gate=true]
    Active --> Active : train_approach [trains := trains + 1]
    Active --> Active : train_leave [trains > 1 / keep gate closed]
    Active --> Clear : train_leave [trains == 1 / open gate, alarm off]
    Clear --> Clear : manual_reset [trains == 0]
```

### 1. Lean 4 で完全証明（Green）

```bash
lean lean/GeneratedCrossingV2.lean
```

```text
Command exited with code 0.
(エラーなし・警告なし・sorry/axiom ゼロ)
```

「最初に安全なこと」「1回イベントが起きても安全なこと」だけでなく、**「列車が何本・どんな順番で来たり去ったりしても絶対に衝突しないこと」** が数学的に証明されました。

### 2. 自動再生成された Python のテストも全件パス（カバレッジ 100%）

Lean 4 が見つけてくれた複線シナリオも回帰テスト（`test_double_track_keeps_gate_closed_until_last_train_leaves`）として追加し、`pytest` を実行します。

```text
python/test_crossing.py::test_initial_state_is_safe PASSED               [ 16%]
python/test_crossing.py::test_single_train_approach_and_leave PASSED     [ 33%]
python/test_crossing.py::test_train_leave_when_no_train_is_noop PASSED   [ 50%]
python/test_crossing.py::test_manual_reset_when_clear PASSED             [ 66%]
python/test_crossing.py::test_manual_reset_ignored_while_train_present PASSED [ 83%]
python/test_crossing.py::test_double_track_keeps_gate_closed_until_last_train_leaves PASSED [100%]

TOTAL                            89      0   100%
============================== 6 passed in 0.07s ===============================
```

---

## Antigravity に「自動でループを回してもらう」ための3つのルール

この仕組みを Google Antigravity 上で毎回ちゃんと回すために、`.agents/rules/mde_verification.md` に次の3つのルールだけ書いておきました。

1. **生成されたコードは直接いじらない**：`lean/Generated*.lean` や `python/generated_*.py` は手編集せず、必ず設計図（`model/*.json`）を直して `codegen.py` で再生成する
2. **ズルを禁止する**：Lean 4 の証明をスキップする `sorry` や、根拠なく正しいと仮定する `axiom` は絶対に入れない
3. **3点セットが全部 Green になるまで完了にしない**：変更したら毎回 `codegen.py`（生成）→ `lean`（数学的証明）→ `pytest`（実行テスト）の3つが通るまで自律的に直し続ける

このルールを置いておくだけで、人間が「Lean も実行して」「Python 側も忘れずに直して」と毎回指示しなくても、**Antigravity 自身が閉ループをぐるぐる回して安全な状態に収束させてくれます**。

---

## 応用編：物理制御だけじゃない — 物流の「在庫引当」でも同じ設計がそのまま使える

ここまで「複線の踏切」という物理制御の安全工学（Safety Engineering）を例に見てきましたが、**「状態（State）とイベント（操作）を 1 つの設計図に書き、絶対に破ってはいけない不変条件を Lean 4 で証明する」**というアプローチは、**物流・EC などの業務情報システム**でもまったく同じように機能します。

たとえば、倉庫の **「在庫引当（Inventory Allocation）」** を考えてみましょう。

### 1. 守るべき不変条件（保存則と安全制約）

倉庫システムには次の 4 つの数字があり、どんな順番で操作が来ても絶対に壊れてはいけない約束があります。

- **総量の保存則**：`物理在庫 (physical_stock) + 出荷済み (shipped) == 累計入荷数 (total_received)`（モノが勝手に増えたり消えたりしない）
- **過剰引当の防止**：`引当済み (allocated) <= 物理在庫 (physical_stock)`（倉庫にある現物以上に引き当てない）

### 2. AI がやりがちな「仕様漏れ」と MDE での一発修正

業務システムでよくあるのが、**「一部出荷したあとの注文キャンセル」** のエッジケースです。

- **V1（バグあり）**：`cancel(qty)` のルールに「キャンセルされたら `allocated` を `qty` 減らす」とだけ書いてしまい、**「残っている引当枠が `qty` 以上あるか（`allocated >= qty`）」** のチェックを書き忘れる。
  - たとえば **10 個引き当てて 6 個出荷済み（残りの引当枠は 4 個）** なのに、元の注文数 10 個でキャンセルリクエストが来ると、計算が破綻してしまいます。
- **Lean 4 の指摘と V2（修正後）**：設計図の `cancel` 遷移条件に `allocated >= qty` を 1 行足して `codegen.py` を叩くだけで、**「残枠 4 個までならキャンセル成功・10 個キャンセルは拒否」** という正しい仕様が Lean 4 と Python の両方に同時反映されます。

このように、鉄道や自動車の制御ロジックであれ、物流の在庫引当・決済・ポイント計算であれ、**「状態遷移と保存則」という数学の言葉に翻訳してしまえば、まったく同じ MDE × Lean 4 の閉ループで守ることができます。**

---

## まとめ：前回の「自販機デモ」から何が進化したのか？

最後に、3つの開発スタイルの違いを並べて整理してみます。

| スタイル | 特徴 | 弱点 / 強み |
| :--- | :--- | :--- |
| **普通の Vibe Coding**（開ループ） | AI がコードを書いてテストを通すだけ | 速いが、テストに書き忘れたエッジケースを見逃す |
| **前回の自販機デモ**（TDD × Lean 4） | Python と Lean 4 を両方書いて検証 | 仕様漏れは見抜けるが、**2箇所を手で同期する手間とズレの危険**が残る |
| **今回の踏切デモ**（MDE × Lean 4 × Antigravity） | **1つの設計図**から全部生成し、Lean が通るまで AI が自動修正 | **設計と実装がズレず**、AI のスピードと数学の確実さを両立できる |

もちろん、前回の記事でも触れたように、**すべての開発に MDE や Lean 4 を使う必要はありません**。

- 画面の見た目調整や、すぐ捨てるプロトタイプ → 普通の Vibe Coding で爆速に作るのがベスト
- 決済・残高・在庫・権限管理・制御系など **「1つのエッジケースで取り返しのつかない事故になる心臓部」** → MDE × Lean 4 の閉ループでガチガチに守る

「普段は軽快に Vibe Coding、心臓部だけ単一モデル × Lean 4 の閉ループで守る」——この使い分けが、AI エージェント時代の現実的で強い設計スタイルだと感じています。

最後までお読みいただきありがとうございました！Antigravity Advent Calendar 2026 の次の記事もお楽しみに！
