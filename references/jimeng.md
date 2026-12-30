# 即梦 (Jimeng / Seedance) in the browser

Seen December 2026; prices and layout change, so always read the page. Most traps (shared free queue, previews instead of originals, sleeping tabs, prices that change after a click) apply to other web video tools too.

- Page: https://jimeng.jianying.com/ai-tool/generate?type=video. Mode 视频生成, model Seedance 2.0 mini, 全能参考, 9:16, 720P. Duration is typed into its box.
- 12 s cost 0 with 「0积分畅用」 on. The free queue takes one job for the whole account; a pair of stills took 5 to 21 minutes and a 10 s video at least 15. If busy, a notice offers 「消耗 N 积分生成」 (72 for 12 s) for a few seconds: check N, then click it.
- Upload: 「+」 then 「上传素材」 calls `showOpenFilePicker`. Before clicking it, add a normal `<input type=file multiple>` to the page, fill it with the `file_upload` tool, and replace `showOpenFilePicker` with a function returning handles (`kind`, `name`, `getFile`) for those files. Files become 图片1, 图片2… in order. Fetching from localhost inside the page gets blocked.
- Prompt: focus the editor, send a paste event with the text, then compare the text length. The editor keeps the last prompt and images, so later versions only need the text replaced.
- After submitting, confirm the job shows in the conversation. A press that seems to do nothing may not have gone in; check before pressing again so you do not pay twice.
- Finished clip: click it, then 下载 (saves to ~/Downloads, about 20 MB). Other sessions may share the account.
- Stills: 图片生成 mode, Seedream 5.5, 4 credits an image (6 at 9:16 2K; two images by default), or 0 in the free queue. Open the ratio panel and read W and H: 9:16 was selected but the size was 1920 × 1080, so two landscape images came out. Clicking another ratio, then 9:16, fixed it.
- Replacing a prompt: click in the editor, cmd+a, Backspace, then paste. A paste over a scripted selection added to the old text until a 250 ms wait was put between them; `ccPaste` in `scripts/jimeng_page.js` does that. A press while another still is generating may not submit.
- Video prices on Seedance 2.0 mini, 720P: 30 credits for 5 s, 72 for 12 s. 首尾帧 (first and last frame) is in the 全能参考 menu.
- 首尾帧 for one simple move (a hand brings something to the lens, a friend runs in): make the two frames as a one-change pair of stills. Five 5 s takes at 3:4 720P (834 × 1112) kept arms and bodies joined, none redone. In this mode the prompt box is a plain textarea: set its value with the native setter and fire an `input` event; the paste helper is for the rich editor.
- Paid jobs run beside a queued free one: three paid 5 s jobs were done in about 4 minutes while the free queue took about 30 minutes for each.
- Approved stills as video references: 「+」 → 生成历史 → 图片, click them in order; no download or upload needed. Newest is first, and image 2 of a pair sits before image 1. Tiles can stay grey for 10 s; check the thumbnails before submitting.
- The crossed-out number is not the price. Turn 「0积分畅用」 off, then read the first number (12 s showed 72, crossed out 108).
- Swapping one thing in a still: put the base still in as 图片1 (用作参考图 under the image), the real product photo as 图片2, and write 「只改一处」 plus everything that must stay. Everything else came out the same five times in a row.
- The duration box keeps an older value, so read it and the price right before submitting.
- 「+」 sometimes needs a second click, and 「0积分畅用」 can switch itself off. After either, look before you press submit.
- 全能参考 follows a still loosely: a product came out about 30% larger than in its still.
- Downloads say 60 fps but hold 24 real frames a second. Run `fps=24` first, or cut points and overlays drift.
- In a fast move, every 4th frame can be a blend of two (double letters, ghost edges). Show the frame before it instead; check the move frame by frame.
- If the page goes blank after a reload, click the conversation in the left sidebar; the jobs are still there.
- Downloading originals: open an image, then 下载 at the top right of the viewer; the up/down arrows step to the previous/next job, the two thumbnails pick image 1 or 2. Chrome silently blocks downloads after about 6 from one tab: open a new tab and carry on. The page's preview `<img>` is only 608 px wide, so never save that instead.
- Chrome puts the 即梦 tab to sleep after a few minutes (zero size, clicks lost). Open a new tab, navigate, and use 「重新编辑」 on the job to get its prompt and images back.
- 「取消生成」 on one queued job asks to cancel ALL queued jobs on the account, other sessions' included. Press 「不取消」 and leave the job; a free one costs nothing.
- The free queue is shared with every other session on the account: 「无限生成最多同时支持1个任务」 means wait and retry, not pay. 「0积分畅用」 can vanish for a while and come back; a "积分消耗过快" promo may pop up — close it.
- A video can be a reference in 全能参考: upload it with the images and it becomes 视频1. The @ list shows file names, not 视频1/图片1, so name each reference by what it shows in the prompt. With a video reference the crossed-out price doubled (216 for 12 s), but the free queue still read 0.
