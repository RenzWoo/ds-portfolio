# Background music

Drop `.mp3` (or `.ogg`/`.wav`) files in this folder, then add them to `playlist.json`.

## Update after adding music

1. Add your audio file to this folder, e.g. `music/my-song.mp3`
2. Edit `music/playlist.json` and add the path:

```json
[
  "music/track1.mp3",
  "music/my-song.mp3"
]
```

3. Commit and push:

```bash
git add music
git commit -m "Add background music tracks"
git push
```

Notes:
- The site picks a random track on each page load/refresh.
- When a track ends, it automatically picks another random track (not the same one, unless only 1 track exists).
- Keep filenames simple (no spaces is safest). `playlist.json` paths are relative to the site root.
