<!--
======================================================================
DeFFcode library source-code is deployed under the Apache 2.0 License:

Copyright (c) 2021 Abhishek Thakur(@abhiTronix) <abhi.una12@gmail.com>

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

   http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
======================================================================
-->

# :material-file-cog: Extracting Video Metadata

> DeFFcode's Sourcer API acts as **Source Probing Utility** for easily probing metadata information for each multimedia stream available in the given video source, and return it as in Human-readable _(as JSON string)_ or Machine-readable _(as Dictionary object)_ type with its [`retrieve_metadata()`](../../reference/sourcer/#deffcode.sourcer.Sourcer.retrieve_metadata) class method. Apart from this, you can also use [`metadata`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.metadata) property object in FFdecoder API to extract this metadata information _(only as JSON string)_.

We'll discuss video metadata extraction using both these APIs briefly in the following recipes:

&thinsp;

!!! warning "DeFFcode APIs requires FFmpeg executable"

    ==DeFFcode APIs **MUST** requires valid FFmpeg executable for all of its core functionality==, and any failure in detection will raise `RuntimeError` immediately. Follow dedicated [FFmpeg Installation doc ➶](../../installation/ffmpeg_install/) for its installation.

??? danger "Never name your python script `deffcode.py`"

    When trying out these recipes, never name your python script `deffcode.py` otherwise it will result in `ModuleNotFound` error.

&thinsp;

## Extracting video metadata using Sourcer API

!!! quote "This is the recommended way for extracting video metadata."

In this example we will probe all metadata information available within `foo.mp4` video file on :fontawesome-brands-windows: Windows machine, and print it in both Human-readable _(as JSON string)_ and Machine-readable _(as Dictionary object)_ types using `retrieve_metadata()` class method in Sourcer API:

!!! info "The Sourcer API's `retrieve_metadata()` class method provides `pretty_json` boolean parameter to return metadata as JSON string _(if `True`)_ and as Dictionary _(if `False`)_."

=== "As JSON string"

    ```python
    # import the necessary packages
    from deffcode import Sourcer

    # initialize and formulate the decoder using suitable source
    sourcer = Sourcer("foo.mp4").probe_stream()

    # print metadata as `json.dump`
    print(sourcer.retrieve_metadata(pretty_json=True))
    ```
    ???+ abstract "After running above python code, the resultant Terminal Output will look something as following on :fontawesome-brands-windows:Windows machine:"
        ```json
        {
          "ffmpeg_binary_path": "C:\\Users\\foo\\AppData\\Local\\Temp\\ffmpeg-static-win64-gpl/bin/ffmpeg.exe",
          "source": "foo.mp4",
          "source_extension": ".mp4",
          "source_video_resolution": [
            1280,
            720
          ],
          "source_video_framerate": 25.0,
          "source_video_pixfmt": "yuv420p",
          "source_video_decoder": "h264",
          "source_video_profile": "Main",
          "source_video_sar": [1, 1],
          "source_video_dar": [16, 9],
          "source_video_color_range": "tv",
          "source_video_color_space": "bt709",
          "source_video_color_primaries": "bt709",
          "source_video_color_transfer": "bt709",
          "source_video_field_order": "progressive",
          "source_duration_sec": 5.31,
          "source_start_sec": 0.0,
          "approx_video_nframes": 133,
          "source_bitrate": "1589k",
          "source_video_bitrate": "1205k",
          "source_audio_bitrate": "384k",
          "source_audio_samplerate": "48000 Hz",
          "source_audio_channel_layout": "5.1",
          "source_audio_sample_fmt": "fltp",
          "source_has_video": true,
          "source_has_audio": true,
          "source_audio_streams": 1,
          "source_has_image_sequence": false,
          "source_tags": {
            "major_brand": "isom",
            "minor_version": "512",
            "compatible_brands": "isomiso2avc1mp41",
            "creation_time": "1970-01-01T00:00:00.000000Z",
            "encoder": "Lavf53.24.2"
          },
          "source_chapters": [],
          "source_programs": [],
          "source_streams": [
            {"index": 0, "id": "0x1", "type": "video", "codec": "h264", "profile": "Main", "language": "und", "start_sec": null, "tbn": 12800.0, "disposition": ["default"], "tags": {"creation_time": "1970-01-01T00:00:00.000000Z", "handler_name": "VideoHandler", "vendor_id": "[0][0][0][0]"}},
            {"index": 1, "id": "0x2", "type": "audio", "codec": "aac", "profile": "LC", "language": "und", "start_sec": null, "tbn": null, "disposition": ["default"], "tags": {"creation_time": "1970-01-01T00:00:00.000000Z", "handler_name": "SoundHandler", "vendor_id": "[0][0][0][0]"}}
          ]
        }
        ```

=== "As Dictionary object"

    ```python
    # import the necessary packages
    from deffcode import Sourcer

    # initialize and formulate the decoder using suitable source
    sourcer = Sourcer("foo.mp4").probe_stream()

    # print metadata as `dict`
    print(sourcer.retrieve_metadata())
    ```
    
    ???+ abstract "After running above python code, the resultant Terminal Output will look something as following on :fontawesome-brands-windows:Windows machine:"
        ```py
        {'ffmpeg_binary_path': 'C:\\Users\\foo\\AppData\\Local\\Temp\\ffmpeg-static-win64-gpl/bin/ffmpeg.exe', 'source': 'foo.mp4', 'source_extension': '.mp4', 'source_video_resolution': [1280, 720], 'source_video_framerate': 25.0, 'source_video_pixfmt': 'yuv420p', 'source_video_decoder': 'h264', 'source_video_profile': 'Main', 'source_video_sar': [1, 1], 'source_video_dar': [16, 9], 'source_video_color_range': 'tv', 'source_video_color_space': 'bt709', 'source_video_color_primaries': 'bt709', 'source_video_color_transfer': 'bt709', 'source_video_field_order': 'progressive', 'source_duration_sec': 5.31, 'source_start_sec': 0.0, 'approx_video_nframes': 133, 'source_bitrate': '1589k', 'source_video_bitrate': '1205k', 'source_audio_bitrate': '384k', 'source_audio_samplerate': '48000 Hz', 'source_audio_channel_layout': '5.1', 'source_audio_sample_fmt': 'fltp', 'source_has_video': True, 'source_has_audio': True, 'source_audio_streams': 1, 'source_has_image_sequence': False, 'source_tags': {'major_brand': 'isom', 'minor_version': '512', 'compatible_brands': 'isomiso2avc1mp41', 'creation_time': '1970-01-01T00:00:00.000000Z', 'encoder': 'Lavf53.24.2'}, 'source_chapters': [], 'source_programs': [], 'source_streams': [{'index': 0, 'id': '0x1', 'type': 'video', 'codec': 'h264', 'profile': 'Main', 'language': 'und', 'start_sec': None, 'tbn': 12800.0, 'disposition': ['default'], 'tags': {'creation_time': '1970-01-01T00:00:00.000000Z', 'handler_name': 'VideoHandler', 'vendor_id': '[0][0][0][0]'}}, {'index': 1, 'id': '0x2', 'type': 'audio', 'codec': 'aac', 'profile': 'LC', 'language': 'und', 'start_sec': None, 'tbn': None, 'disposition': ['default'], 'tags': {'creation_time': '1970-01-01T00:00:00.000000Z', 'handler_name': 'SoundHandler', 'vendor_id': '[0][0][0][0]'}}]}
    
        ```

&nbsp;

## Inspecting streams, chapters and programs using Sourcer API

Besides the selected video and audio stream, Sourcer API also reports every embedded stream, along with container tags, chapters and programs:

| Metadata Key | Contents |
|:---:|:---|
|`source_streams`| Every stream _(video, audio, subtitle, data, attachment)_ as a dictionary with `index` _(absolute `0:N`)_, `id` _(e.g. MPEG-TS PID `0x100`, else `""`)_, `type`, `codec`, `profile`, `language`, `start_sec` _(`None` when not reported, e.g. older FFmpeg)_, `tbn` _(time base denominator)_, `disposition` _(flags such as `default`, `forced`, `dub`, `hearing_impaired`, `attached_pic`)_ and `tags` keys. |
|`source_tags`| Container tags, e.g. `title`, `creation_time`. |
|`source_chapters`| Chapters as dictionaries with `start_sec`, `end_sec` and `tags` keys. |
|`source_programs`| Programs _(e.g. MPEG-TS services)_ as dictionaries with `id`, `streams` _(absolute stream indexes)_ and `tags` keys. |

!!! tip "`disposition` flags are named as in FFmpeg's `-dispositions` list, and `id`/`language` as FFmpeg reports them, so they can be reused in FFmpeg [stream specifiers](https://ffmpeg.org/ffmpeg.html#Stream-specifiers-1) _(e.g. `0:disp:default`, `0:i:0x100` or `0:m:language:eng`)_. The `disp:` specifier needs FFmpeg `7.1` or newer, so use the absolute `index` _(e.g. `0:1`)_ on older FFmpeg."

In this example we will list all streams of a video file _(say `foo.mkv`)_, find its French audio stream, and probe that stream's channel layout and sample format by passing its per-type index to `default_stream_indexes` parameter of `probe_stream()` method:

```python
# import the necessary packages
from deffcode import Sourcer

# probe source metadata
metadata = Sourcer("foo.mkv").probe_stream().retrieve_metadata()

# list all streams
for stream in metadata["source_streams"]:
    print(stream["index"], stream["type"], stream["codec"], stream["language"], stream["disposition"])

# list chapters
for chapter in metadata["source_chapters"]:
    print(chapter["start_sec"], chapter["end_sec"], chapter["tags"].get("title", ""))

# find per-type index of French audio stream (`0:a:N`)
audio_streams = [s for s in metadata["source_streams"] if s["type"] == "audio"]
index = next(i for i, s in enumerate(audio_streams) if s["language"] == "fre")

# probe selected audio stream
metadata = Sourcer("foo.mkv").probe_stream(default_stream_indexes=(0, index)).retrieve_metadata()
print(metadata["source_audio_channel_layout"], metadata["source_audio_sample_fmt"])
```

??? abstract "After running above python code, the resultant Terminal Output will look something as following:"
    ```sh
    0 video hevc  ['default']
    1 audio aac eng ['default']
    2 audio opus fre ['dub', 'hearing_impaired']
    3 audio flac  []
    0.0 1.0 Intro
    1.0 2.0 Outro
    mono fltp
    ```

&nbsp;

## Extracting video metadata using FFdecoder API

In this example we will probe all metadata information available within `foo.mp4` video file on :fontawesome-brands-windows: Windows machine, and print it as JSON string using  [`metadata`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.metadata) property object in FFdecoder API.

!!! note "You can also update video's metadata by using the same overloaded [`metadata`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.metadata) property object in FFdecoder API. More information can be found in this [Advanced Recipe :material-pot-steam: ➶](../advanced/update-metadata/#overriding-source-video-metadata-in-ffdecoder-api)"

```python
# import the necessary packages
from deffcode import FFdecoder

# initialize and formulate the decoder using suitable source
decoder = FFdecoder("foo.mp4").formulate()

# print metadata as `json.dump`
print(decoder.metadata)

# terminate the decoder
decoder.terminate()
```
??? abstract "After running above python code, the resultant Terminal Output will look something as following on :fontawesome-brands-windows:Windows machine:"
    ```json
    {
      "ffmpeg_binary_path": "C:\\Users\\foo\\AppData\\Local\\Temp\\ffmpeg-static-win64-gpl/bin/ffmpeg.exe",
      "source": "foo.mp4",
      "source_extension": ".mp4",
      "source_video_resolution": [
        1280,
        720
      ],
      "source_video_framerate": 25.0,
      "source_video_pixfmt": "yuv420p",
      "source_video_decoder": "h264",
      "source_video_profile": "Main",
      "source_video_sar": [1, 1],
      "source_video_dar": [16, 9],
      "source_video_color_range": "tv",
      "source_video_color_space": "bt709",
      "source_video_color_primaries": "bt709",
      "source_video_color_transfer": "bt709",
      "source_video_field_order": "progressive",
      "source_duration_sec": 5.31,
      "source_start_sec": 0.0,
      "approx_video_nframes": 133,
      "source_bitrate": "1589k",
      "source_video_bitrate": "1205k",
      "source_audio_bitrate": "384k",
      "source_audio_samplerate": "48000 Hz",
      "source_audio_channel_layout": "5.1",
      "source_audio_sample_fmt": "fltp",
      "source_has_video": true,
      "source_has_audio": true,
      "source_audio_streams": 1,
      "source_has_image_sequence": false,
      "source_tags": {
        "major_brand": "isom",
        "minor_version": "512",
        "compatible_brands": "isomiso2avc1mp41",
        "creation_time": "1970-01-01T00:00:00.000000Z",
        "encoder": "Lavf53.24.2"
      },
      "source_chapters": [],
      "source_programs": [],
      "source_streams": [
        {"index": 0, "id": "0x1", "type": "video", "codec": "h264", "profile": "Main", "language": "und", "start_sec": null, "tbn": 12800.0, "disposition": ["default"], "tags": {"creation_time": "1970-01-01T00:00:00.000000Z", "handler_name": "VideoHandler", "vendor_id": "[0][0][0][0]"}},
        {"index": 1, "id": "0x2", "type": "audio", "codec": "aac", "profile": "LC", "language": "und", "start_sec": null, "tbn": null, "disposition": ["default"], "tags": {"creation_time": "1970-01-01T00:00:00.000000Z", "handler_name": "SoundHandler", "vendor_id": "[0][0][0][0]"}}
      ],
      "ffdecoder_operational_mode": "Video-Only",
      "output_frames_pixfmt": "rgb24"
    }
    ```

&nbsp;