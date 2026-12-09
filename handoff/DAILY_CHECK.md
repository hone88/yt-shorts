# DAILY_CHECK｜毎日のチェック手順（11/21 ゆうき指示）

投稿は2〜3日に1回。でも**チェックは毎日**やる。この会話の中で、毎日12:47に send_later で自分を起こしてやる（終わったら翌日分を予約し直す）。「おはよう」でも、この順。
道具：内蔵ブラウザ（mcp__remote-devices__Claude_Browser__*。YouTube Studio / TikTok Studio / Instagram / note / X / Threads はログイン済み）。

## 1．数字を見る（スクショで残す）
- YouTube Studio・TikTok Studio・Instagram インサイト・note ダッシュボードを開き、直近2本の数字をスクショ。
- 数字は PROGRESS_STATUS.md に1行で追記。前回との差と経過時間も書く。
- 新しいコメントを全部読んで、全部に短く返信する（11/26 ゆうき「コメント大事」）。YouTube Studio のコメント欄・TikTok Studio のコメント・Business Suite のやることリスト。リクエストは「題材候補」に、間違いの指摘は最優先で対応（訂正の返信・概要欄に1行）。
  - **12/9追記：コメントは6か所すべて見る**。①note（`/api/v2/creators/ai_1h_yuki/contents?kind=note` で記事一覧→ commentCount>0 の記事を `/api/v3/notes/<key>/note_comments` で見て is_creator_replied=false に返信。返信は POST 同URL `{comment:{type:'root',children:[{type:'element',tag_name:'p',children:[{type:'text',value:本文}]}]},acknowledgement:false,parent_key:<コメントkey>}`、スキは POST `.../note_comments/<key>/likes`）②YouTube Studio（**「返信状況：未返信」フィルタは外す**。ハートを付けただけで未返信扱いから外れて見落とす。内蔵ブラウザが隠れていると一覧が出ないので Edge で開く）③TikTok Studio コメント ④Business Suite 受信箱の Facebookコメント・Instagramコメント ⑤X 通知の @ツイート ⑥Threads アクティビティ（**ゆうきが自分で出した投稿（Muse・LINE連携など AI副業の実験以外）への返信には触らない。ゆうきが自分で返す**）。古いものも「返信が遅くなってすみません」で返す。

## 2．公開したものを「静止画」で確認する
- 公開済みの動画は、YouTube/TikTok/Instagram の実際の画面でスクショ（1コマ目・字幕の位置・UIとかぶっていないか・サムネ）。
- 動画ファイルは check_motion.py に加え、場面ごとに1枚ずつ静止画を書き出して目で見る（文字の切れ・重なり・崩れたコマ・誤字）。
- note は公開ページをスクショし、画像が全部表示されているか、YouTubeの埋め込み、タグ、リンク切れを確認。
- 見つけた問題は、直せるものはその日に直す。直せないものは DECISION_LOG の「指摘されて直したこと」に書く。

## 3．トレンドを調べる
- WebSearch で「今流行っているショートのジャンル（日本・YouTube Shorts / TikTok / リール）」を見る。
- 実際の例を2〜3本見て、**次の動画に使える具体策を1つ**に落とす（型だけ借りる。台詞・絵・キャラは写さない）。

## 4．参考動画を見直す
- ゆうきが送った参考動画（もしもの続き以外の他人の動画）と、自分の過去の伸びた回を、毎日1本見直す。
- 参考動画は届いたら refs/ に「コマのシート（3秒ごと）＋気づいたことのメモ」を残す（動画ファイルはセッションが変わると消えるため）。
- 見直して「今の自分の動画と違うところ」を1つ書く。

## 5．次の投稿の準備
- ローテーション：感動系 → もしも系 → 勝手にPR系（2日おき・20:00）。note は動画の翌日（2日おき）。**noteを出さない日は、Xに「今日の数字」を1投稿**（11/25 ゆうきOK。例：「お米の回、24時間で◯回。いちばん伸びたのはInstagram」。Threadsにも同じ文）。
- 冒頭：0秒のコマで何かがもう動いている＋0秒に効果音（11/29 トレンドより）。
- 映像：1場面ごとに場所かカメラを変える（人物＋カードだけの場面を続けない）。出す前に ffmpeg の scene>0.25 で切り替えが10秒あたり2回以上、3秒ごとのコマのシートで同じ絵が続いていないか確認（11/26 ゆうき指摘）。
- 台本の時点で「数字は合っているか」「その場面はそもそも起こるのか」を出典つきで確かめる。
- note の作業時間の行（11/21 ゆうき：AとBの組み合わせ）：「今日、僕が実際に手を動かした時間：約◯分（Claudeへの返事・確認だけ。作業と投稿はClaudeが全部やりました）」。分数はゆうきのメッセージから見た目安。返事も0なら「0分（確認だけ）」。「出していい？」のときに分数を直してもらう。
- note：親しみのある話し言葉で、短い段落。**スクショ・図を必ず添付**（見出しごとに1枚目安）。day18_v2 の型、前回動画のURLは冒頭に1行。

## 6．投稿の確認ルール
- **11/22〜 投稿は確認なしで出してよい**（ゆうき「全部投稿していいよ許可求めんで」）。出したら何を出したかだけ報告する。
- お店へのDMなど、もしもの続き・ai_1h_yuki 以外の相手に送るものだけは、送る前に一言伝える。
- TikTok：Claude in Chrome（@moshimono_tsuzuki でログイン済み）の file_upload。10MBまでなので2パスで約9.3MBに圧縮→PCの Videos\もしもの続き に保存（11/25〜 借りたPC laptop-n7558ivf：C:\Users\hit2025\Videos\もしもの続き。ブラウザ拡張は Edge に入っている。約3週間。返すときは全サービスからログアウトして拡張を外す）→device_stage_files→/mnt/user-data/uploads/Videos/もしもの続き/ のパスで file_upload。
- Instagram：**キャプションは JS の paste ではなく本物のキー入力（computer type・改行なし）で入れ、欄の外をクリックしてから本物のクリックで「次へ」**。シェア画面で「Instagramリール動画のプレビュー」に切り替えて下までスクロールし、本文が出ているか確認（11/27 抜け、11/29 で確認済みの方法）。
- Instagram：**Meta Business Suite**（Claude in Chrome・business.facebook.com、asset_id=1455644864300237）で予約投稿する（11/24 連携済み）。インスタ本体へのブラウザログインはしない。投稿一覧は /latest/posts/published_posts/?platform=Instagram で確認。
- note：Claude in Chrome（ai_1h_yuki）。本文は text/html の paste、YouTube URL は行末で Enter すると埋め込み。画像は、ページに一時の file input を作って file_upload → 置き場所の段落を選択して0.5秒待つ → File を paste → 置き場所の文字を Delete と BackSpace で消す。見出し画像は input.click を差しかえて「画像をアップロード」→「保存」。タグは公開設定のハッシュタグ欄。
- X：内蔵ブラウザ（ai_1h_yuki）。**本文は改行を入れない**（execCommand で改行を入れると最後の行しか投稿されなかった・11/27）。日本語は約120字まで（長いと Premium の画面に飛ぶ）。Threads：内蔵ブラウザで本文入力後 ctrl+Enter で投稿。
- X・Threads：execCommand の insertText だと本文が二重になったり空のままになることがある。**本文欄をクリックしてから computer type（本物のキー入力）**で入れる（11/30）。X は Edge ではログインしていないので内蔵ブラウザで。
- PCがスリープするとすべて止まる（11/22に2回）。

## 7．最後に
- PROGRESS_STATUS.md に毎日1行：「①数字 ②トレンド ③参考動画 ④静止画確認」を ○／× で残す（11/25 抜けが見えるように）。
- PCにつながらない日も、②トレンドと次の台本はクラウドだけで進める。
- DECISION_LOG.md・PROGRESS_STATUS.md を更新して commit / push。
- ゆうきには、今日分かったことを3行＋要対応だけ送る。

## 12/5 追記
- PCが変わった：接続フォルダは C:\Users\CR25026\Videos（投稿用の動画は moshimo\ に置く）。
- ブラウザ操作（tabs_context など）が何時間も返ってこないことがある。投稿は締め切りの2時間前までに始める。
- 毎日チェックの最後の「翌日の予約」は、PROGRESS_STATUS を書く前に先に入れる（12/2 に入れ忘れて3日止まった）。
- note の見出し画像の強調色は**いつも水色（#22d3ee）**。結果の良し悪しで色を変えない（12/5 ゆうきOK。32・37日目のピンクは水色に差しかえる）。

## 12/7 追記
- 内蔵ブラウザで note が使える（ログイン済み）。editor.note.com から raw.githubusercontent.com への fetch は通る → 本文 json・画像を fetch して paste、見出し画像も input.click 差しかえでOK。
- 内蔵ブラウザの business.facebook.com は未ログイン（パスワードは入れない）→ Business Suite は Edge で。
- TikTok は CSP で外部 fetch・window.open が通らない → TikTok への動画アップは Edge（file_upload）で。
