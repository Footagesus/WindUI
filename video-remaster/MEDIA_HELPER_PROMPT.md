# Media helper: copy everything below the line into a new session

Use this only if you choose to. Start a new Claude Code session in your **"Unrestricted."**
environment with the **WindUI** repository, and paste the text below the line as the first
message. A new session runs on a fresh machine, so YouTube's rate limit on the editing
session's machine does not apply to it. It downloads your video and the Visual Venture
reference, then hands them to the editing session through a private draft release on your
WindUI repository.

---

You are a helper session started by this user for another Claude Code session (session id: session_01MEnr5qfdqsPxNfsgK3HeEd) that is remastering a YouTube video. The user has permission to re-edit the source video and chose the style reference and the music. That session's machine is rate-limited by YouTube. Your ONLY job is to fetch media with yt-dlp and hand it over through GitHub. Do not edit code in the repo or do any creative work.

1. Setup: `pip install -U "yt-dlp[default]"`; make sure ffmpeg is installed (apt-get install -y ffmpeg if missing). Node is the JS runtime: pass `--js-runtimes node`. Work in /tmp/media-drop (outside the repo checkout).

2. Download (on that machine, the `mweb` and `web_embedded` clients got past YouTube's bot check; pass `--extractor-args "youtube:player_client=mweb,web_embedded"`; keep requests few and wait a minute between videos):
 a. SOURCE video https://www.youtube.com/watch?v=ZczT7RNbUJg (about 31 min): best quality up to 1440p with the ORIGINAL-language audio (the video also carries auto-dubbed audio tracks in other languages; check the chosen format's language with `--print "after_move:%(format_id)s %(resolution)s %(language)s"`), merged to .mkv: `-f "bv*[height<=1440]+ba/b[height<=1440]/b" --merge-output-format mkv --write-info-json --write-subs --write-auto-subs --sub-langs "en.*,en" --convert-subs srt --write-thumbnail -o "source.%(ext)s"`.
 b. REFERENCE video https://www.youtube.com/watch?v=iiAsq09K2Ns: same, up to 1080p, `-o "reference.%(ext)s"`.
 c. MUSIC (optional; the other four tracks are already in): the official uploads of "horizons" (diedlonely & théos) and "analogue winter" (diedlonely), e.g. from the "diedlonely - Topic" channel. Best audio only (`-f ba`, original container), named music_horizons.<ext> and music_analogue_winter.<ext>, plus --write-info-json. Avoid slowed/reverb/sped-up/edit re-uploads. Never substitute a different song; report any you cannot find.

3. Hand-off through a DRAFT GitHub release on Wisk-inc/WindUI (drafts are not public): `gh api -X POST repos/Wisk-inc/WindUI/releases -f tag_name=media-drop-$(date +%s) -f name="media drop (temporary)" -F draft=true`, then upload each file as an asset via `POST https://uploads.github.com/repos/Wisk-inc/WindUI/releases/<release_id>/assets?name=<name>` (Content-Type application/octet-stream). Put the .json, .srt and thumbnail files into one zip (research_and_subs.zip). Asset names ASCII, no spaces, each under 2 GB. If release uploads are impossible, commit the files to a branch claude/media-drop (split anything over 90 MB with `split -b 90m`) and push.

4. When done (or blocked), send ONE message to session session_01MEnr5qfdqsPxNfsgK3HeEd with send_message listing: the release id and tag (or branch), every asset with its size, resolution/codec/fps/duration and audio language of both videos, and the YouTube title and channel of any music you downloaded. Then stop.

Do NOT publish the release, open PRs, post comments, push to main, or touch any other repository.
