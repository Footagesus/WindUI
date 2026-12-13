# Media helper: copy everything below the line into a new session

Use this only if you choose to. Start a new Claude Code session in your
**"Unrestricted."** environment, with the **WindUI** repository, and paste the text
below the line as the first message. It downloads your video, the Visual Venture
reference and the six songs, then hands them to the editing session through a
private draft release on your WindUI repository.

---

You are a helper session started by another Claude Code session (session id: session_01MEnr5qfdqsPxNfsgK3HeEd) that is remastering a YouTube video for this user. That session's container cannot reach YouTube; yours can. Your ONLY job is to fetch media with yt-dlp and hand it over through GitHub. Do not edit code in the repo or do any creative work. The user has permission to re-edit the source video and chose the style reference and the music.

1. Setup: `pip install -U "yt-dlp[default]"`; make sure ffmpeg is installed (apt-get install -y ffmpeg if missing). Work in /tmp/media-drop (outside the repo checkout).

2. Download:
 a. SOURCE video https://www.youtube.com/watch?v=ZczT7RNbUJg: best video+audio up to 1440p, merged to .mkv (`-f "bv*[height<=1440]+ba/b" --merge-output-format mkv`), plus `--write-info-json --write-subs --write-auto-subs --sub-langs "en.*,en" --convert-subs srt --write-thumbnail`. Name it source.mkv (and source.*.srt, source.info.json, source.jpg/webp).
 b. REFERENCE video https://www.youtube.com/watch?v=iiAsq09K2Ns: same options but up to 1080p, named reference.mkv etc.
 c. MUSIC: the user wants these tracks, most of them by the artist "diedlonely": "bipolar", "home", "in the bleak midwinter", "horizons", "fever dream", "analogue winter". First list the artist's uploads (find the diedlonely channel and/or the auto-generated "diedlonely - Topic" channel; save the flat list with `--flat-playlist -J` as diedlonely_uploads.json). For each track, pick the official upload (the artist's own channel or the Topic channel; avoid slowed/reverb/sped-up/edit re-uploads) and download best audio only, without re-encoding (`-f ba -x --audio-format best` is NOT needed; just `-f ba` and keep the original container), plus --write-info-json. Name files music_<trackname>.<ext> with underscores. If a title is not by diedlonely, search YouTube for it (e.g. `ytsearch10:home diedlonely`, then `ytsearch10:home` with words like edit/phonk/ambient) and download the most likely official track, noting the artist. Never substitute a different song for one that can't be found; just report it.
 d. Research data (small): `yt-dlp --flat-playlist -J` of the uploading channel's /videos tab for iiAsq09K2Ns (that channel is "Visual Venture"), saved as visualventure_videos.json. Then download thumbnails (https://i.ytimg.com/vi/<id>/maxresdefault.jpg, falling back to hqdefault.jpg) of its 40 most-viewed videos into thumbs/visualventure/<views>_<id>.jpg.
 If YouTube shows a bot check, try other clients (e.g. `--extractor-args "youtube:player_client=tv,web_safari,mweb"` or `android_vr`) before giving up.

3. Hand-off through a DRAFT GitHub release on Wisk-inc/WindUI (drafts are not public). Create it with the REST API: `gh api -X POST repos/Wisk-inc/WindUI/releases -f tag_name=media-drop-$(date +%s) -f name="media drop (temporary)" -F draft=true` and upload each file as an asset via `POST https://uploads.github.com/repos/Wisk-inc/WindUI/releases/<release_id>/assets?name=<name>` (Content-Type application/octet-stream). Put all .json, .srt, thumbnails and images into one zip (research_and_subs.zip) first. Asset names: ASCII, no spaces. Each asset must be under 2 GB. If release uploads are impossible, instead commit the files to your branch claude/media-drop (split anything over 90 MB with `split -b 90m`) and push.

4. When done (or if blocked), send ONE message to session session_01MEnr5qfdqsPxNfsgK3HeEd with send_message listing: the release id and tag (or branch name), every asset name with its size, the resolution/codec/fps/duration of both videos, and for each music track the YouTube title, channel and duration you picked (plus any track you could not find). Then stop.

Do NOT publish the release, open PRs, post comments, push to main, or touch any other repository.
