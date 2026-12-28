# 3Dデータのライセンス / License of the 3D data

対象: `data/*.json` の3D形状(加工後のデータ)、および `screenshot.png`。`chicken/` 以下は独自に作ったもので、対象外です。

BodyParts3D, © The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan

- ライセンス: [CC 表示-継承 2.1 日本](https://creativecommons.org/licenses/by-sa/2.1/jp/)
- 原データ: [BodyParts3D / ライフサイエンス統合データベースセンター](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/desc.html)
- 入手元: [Kevin-Mattheus-Moerman/BodyParts3D](https://github.com/Kevin-Mattheus-Moerman/BodyParts3D)(STL版)

加工後のデータも CC 表示-継承 2.1 日本 で提供します。再配布や改変の際は、上のクレジットと、変更した旨を残してください。

## 変更点

- ポリゴン数の削減、座標の量子化、圧縮、座標軸の変換
- 頭髪・眉毛・陰毛のパーツを除外
- 日本語名、分類、解説、腱の濃淡データを追加
- 原データにない末梢神経、四肢の血管、脊髄、肋間動脈、甲状腺、舌などを模式的に追加(データ中の `"sch": 1`)。これらは原データの一部ではありません

## 公式の現行ライセンスについて

公式アーカイブの[ライセンスページ](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html)(2025年2月27日更新)は、現在 CC 表示 4.0 国際 と記載しています。このリポジトリは、入手した STL 版に付いていた CC 表示-継承 2.1 日本 に従っています。
