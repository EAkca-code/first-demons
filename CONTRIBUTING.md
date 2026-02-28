## Releasing a new version

1. Run `scripts/compress_repo.sh` to create a zip archive of the main branch with the last 25 commits. This ensures the version check will pass by using ancestor commits if someone just downloaded the zip and the gist has not yet been updated. This can perhaps be better calculated, but 25 commits is a likely a good buffer. Upload the zip file to the [google drive](https://drive.google.com/drive/folders/1lIMbP5rbv-z7p_k7d64OF6NYIlGDy0M3) replacing the old file. Doing the zip file first will be good for automation later.

2. Manually run the pipeline for `main` from the [new pipeline page](https://nova.teachx.ai/teachxai/swe-arena/-/pipelines/new) and the `update-version` stage will update the gist with the HEAD commit of main.
