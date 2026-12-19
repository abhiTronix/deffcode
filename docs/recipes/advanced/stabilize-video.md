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

# :material-video-stabilization: Stabilizing Video

> Handheld, drone and action camera footage is often shaky. The [`-stabilize`](../../reference/ffdecoder/params/#b-exclusive-parameters) exclusive parameter smooths it through FFmpeg's [vid.stab](https://github.com/georgmartius/vid.stab) filters, before frames reach your code.

Stabilization takes two passes over the source, and FFdecoder runs both for you:

1. [`formulate()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.formulate) reads the whole source with the [`vidstabdetect`](https://ffmpeg.org/ffmpeg-filters.html#vidstabdetect) filter, which saves camera motion to a temporary file.
2. Frames are then decoded as usual, with the [`vidstabtransform`](https://ffmpeg.org/ffmpeg-filters.html#vidstabtransform) filter correcting that motion.

We'll discuss video stabilization in the following recipes:

&thinsp;


!!! warning "DeFFcode APIs requires FFmpeg executable"

    ==DeFFcode APIs **MUST** requires valid FFmpeg executable for all of its core functionality==, and any failure in detection will raise `RuntimeError` immediately. Follow dedicated [FFmpeg Installation doc ➶](../../installation/ffmpeg_install/) for its installation.

??? info "Additional Python Dependencies for following recipes"

    Following recipes requires additional python dependencies which can be installed easily as below:

    - [x] **OpenCV:** OpenCV is required for previewing and encoding video frames. You can easily install it directly via [`pip`](https://pypi.org/project/opencv-python/):

        ??? tip "OpenCV installation from source"

            You can also follow online tutorials for building & installing OpenCV on [Windows](https://www.learnopencv.com/install-opencv3-on-windows/), [Linux](https://www.pyimagesearch.com/2018/05/28/ubuntu-18-04-how-to-install-opencv/), [MacOS](https://www.pyimagesearch.com/2018/08/17/install-opencv-4-on-macos/) and [Raspberry Pi](https://www.pyimagesearch.com/2018/09/26/install-opencv-4-on-your-raspberry-pi/) machines manually from its source. 

            :warning: Make sure not to install both *pip* and *source* version together. Otherwise installation will fail to work!

        ??? info "Other OpenCV binaries"

            OpenCV maintainers also provide additional binaries via pip that contains both main modules and contrib/extra modules [`opencv-contrib-python`](https://pypi.org/project/opencv-contrib-python/), and for server (headless) environments like [`opencv-python-headless`](https://pypi.org/project/opencv-python-headless/) and [`opencv-contrib-python-headless`](https://pypi.org/project/opencv-contrib-python-headless/). You can also install ==any one of them== in similar manner. More information can be found [here](https://github.com/opencv/opencv-python#installation-and-usage).


        ```sh
        pip install opencv-python       
        ```

    - [x] **VidGear:** VidGear is required for lossless encoding of video frames into file/stream. You can easily install it directly via [`pip`](https://pypi.org/project/opencv-python/):

        ```sh
        pip install vidgear[core]       
        ```


!!! note "Always use FFdecoder API's [`terminate()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.terminate) method at the end to avoid undesired behavior."


!!! danger "==WriteGear's Compression Mode support for FFdecoder API is currently in beta so you can expect much higher than usual CPU utilization!=="

!!! warning "`formulate()` blocks until the first pass ends"

    Expect minutes for long videos: on a 16-thread machine, it ran at about 180 fps for a 720p video. To stabilize only a part of the video, limit it with `-frames:v`, or with `-ss` and `-t` in `-ffprefixes`.

&thinsp;

## Checking FFmpeg for vid.stab support

vid.stab is optional in FFmpeg, so not every build includes it. This command must list both the `vidstabdetect` and `vidstabtransform` filters:

=== ":material-linux: Linux / :material-apple: MacOS"

    ```sh
    ffmpeg -hide_banner -filters | grep vidstab
    ```

=== ":fontawesome-brands-windows: Windows"

    ```sh
    ffmpeg -hide_banner -filters | findstr vidstab
    ```

If nothing is listed, use another FFmpeg build, through the [`custom_ffmpeg`](../../reference/ffdecoder/params/#custom_ffmpeg) parameter if you don't want to replace the installed one. vid.stab is GPL licensed, so look for a GPL build, as LGPL ones never include it. On Linux, you can also [compile FFmpeg with vid.stab](#compiling-ffmpeg-with-vidstab) yourself.

!!! info "Without vid.stab, your code still works: FFdecoder logs a warning, and yields the original frames."

&thinsp;

## Stabilizing a video file

In this example we will stabilize a shaky video file _(say `foo.mp4`)_, and preview its **BGR24** frames using OpenCV Library's `cv2.imshow()` method:

```python
# import the necessary packages
from deffcode import FFdecoder
import cv2

# enable video stabilization
ffparams = {"-stabilize": True}

# initialize and formulate the decoder (waits for the first pass)
decoder = FFdecoder("foo.mp4", frame_format="bgr24", **ffparams).formulate()

# grab the stabilized BGR24 frames from the decoder
for frame in decoder.generateFrame():

    # check if frame is None
    if frame is None:
        break

    # {do something with the frame here}

    # Show output window
    cv2.imshow("Output", frame)

    # check for 'q' key if pressed
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

# close output window
cv2.destroyAllWindows()

# terminate the decoder
decoder.terminate()
```

&thinsp;

## Tuning the stabilization

Assign a dictionary of vid.stab options to `-stabilize` instead of `True`. Options of both filters go in the same dictionary, and FFdecoder passes each one to its filter:

| Option | Default | Description |
|---|---|---|
| `shakiness` | `5` | How shaky the video is, from `1` _(little)_ to `10` _(strong)_. Higher values are slower. |
| `smoothing` | `15` | Number of frames, before and after each one, used to smooth its motion. Higher values give steadier video, but may need more zoom. |
| `zoom` | `0` | Extra zoom in percent, to hide moving borders. Negative values zoom out. |
| `optzoom` | `1` | Automatic zoom that hides borders: `0` _(none)_, `1` _(same for whole video)_ or `2` _(changes over time)_. |
| `crop` | `keep` | Fills borders that are still visible with the previous frame _(`keep`)_, or with black _(`black`)_. |
| `optalgo` | `gauss` | Algorithm smoothing the camera path: `gauss`, `avg` or `opt`. |

See FFmpeg docs for every option of [`vidstabdetect`](https://ffmpeg.org/ffmpeg-filters.html#vidstabdetect) and [`vidstabtransform`](https://ffmpeg.org/ffmpeg-filters.html#vidstabtransform).

In this example we will stabilize a very shaky video file _(say `foo.mp4`)_ more strongly:

```python
# import the necessary packages
from deffcode import FFdecoder

# define vid.stab options
ffparams = {"-stabilize": {"shakiness": 8, "smoothing": 30, "zoom": 2}}

# initialize and formulate the decoder
decoder = FFdecoder("foo.mp4", frame_format="bgr24", **ffparams).formulate()

# grab the stabilized BGR24 frames from the decoder
for frame in decoder.generateFrame():

    # check if frame is None
    if frame is None:
        break

    # {do something with the frame here}

# terminate the decoder
decoder.terminate()
```

!!! info "Why `optalgo` defaults to `gauss`"

    FFmpeg's own default, `opt`, zooms even steady video in by about 15% with vid.stab 1.3 and newer, while older versions silently use `gauss` instead. FFdecoder therefore always starts with `gauss`, so that results don't depend on the vid.stab version. Use `{"optalgo": "opt"}` to switch.

&thinsp;

## Simulating a tripod

If the camera was meant to stay still, the `tripod` option removes all of its motion. Its value is the number of the frame that all others are aligned to:

```python
# align every frame to the first one
ffparams = {"-stabilize": {"tripod": 1}}
```

!!! warning "Don't use it with a camera that pans or moves around, as frames get shifted out of view."

&thinsp;

## Saving the stabilized video

In this example we will stabilize a video file _(say `foo.mp4`)_, and encode its frames into another video file _(say `output_foo.mp4`)_ using WriteGear API with controlled framerate:

```python
# import the necessary packages
from deffcode import FFdecoder
from vidgear.gears import WriteGear
import json

# initialize and formulate the decoder
decoder = FFdecoder("foo.mp4", frame_format="bgr24", **{"-stabilize": True}).formulate()

# retrieve framerate from JSON Metadata and pass it as `-input_framerate`
# parameter for controlled framerate
output_params = {
    "-input_framerate": json.loads(decoder.metadata)["source_video_framerate"],
}

# Define writer with default parameters and suitable
# output filename for e.g. `output_foo.mp4`
writer = WriteGear(output="output_foo.mp4", **output_params)

# grab the stabilized BGR24 frames from the decoder
for frame in decoder.generateFrame():

    # check if frame is None
    if frame is None:
        break

    # {do something with the frame here}

    # writing BGR24 frame to writer
    writer.write(frame)

# terminate the decoder
decoder.terminate()

# safely close writer
writer.close()
```

&thinsp;

## Reusing the motion file

The first pass is the slow one, and `-stabilize` repeats it every time. To try several `smoothing` values, or to add filters **after** stabilization, run the first pass once yourself:

```sh
ffmpeg -i foo.mp4 -vf vidstabdetect=shakiness=8:result=foo.trf -f null -
```

Then apply the saved motion file _(say `foo.trf`)_ with the `-vf` parameter. vid.stab authors recommend the `unsharp` filter after it, as stabilization slightly blurs frames:

```python
# import the necessary packages
from deffcode import FFdecoder

# apply the motion file, then sharpen
ffparams = {
    "-vf": "vidstabtransform=input=foo.trf:smoothing=30:optalgo=gauss,"
    + "unsharp=5:5:0.8:3:3:0.4"
}

# initialize and formulate the decoder
decoder = FFdecoder("foo.mp4", frame_format="bgr24", **ffparams).formulate()

# grab the stabilized BGR24 frames from the decoder
for frame in decoder.generateFrame():

    # check if frame is None
    if frame is None:
        break

    # {do something with the frame here}

# terminate the decoder
decoder.terminate()
```

!!! danger "None of the checks of `-stabilize` apply here"

    - If the motion file is missing, or FFmpeg has no vid.stab, **no frames** are decoded. Enable [`-capture_stderr`](../../reference/ffdecoder/params/#b-exclusive-parameters) to log the reason.
    - Both passes must use the same source, and the same filters before vid.stab.
    - For RGB sources _(e.g. PNG sequences, GIF)_, add `format=yuv444p,` before both filters, as some FFmpeg builds crash otherwise.

&thinsp;

## Compiling FFmpeg with vid.stab

??? example "Instructions for :material-linux: Linux"

    These need `git`, `cmake`, `make`, `gcc`, `pkg-config` and `nasm`:

    ```sh
    # 1. compile and install vid.stab
    git clone https://github.com/georgmartius/vid.stab.git
    cmake -S vid.stab -B vid.stab/build -DCMAKE_BUILD_TYPE=Release
    cmake --build vid.stab/build -j
    sudo cmake --install vid.stab/build
    sudo ldconfig

    # 2. compile and install FFmpeg (add other options you need, e.g. `--enable-libx264`)
    git clone --depth 1 -b n8.1 https://github.com/FFmpeg/FFmpeg.git
    cd FFmpeg
    ./configure --enable-gpl --enable-libvidstab
    make -j
    sudo make install
    ```

    | Problem | Remedy |
    |---|---|
    | `libvidstab is gpl and --enable-gpl is not specified` | Add `--enable-gpl` to `./configure` |
    | `./configure` stops as `nasm` is missing | Install it, or add `--disable-x86asm` _(slower FFmpeg)_ |
    | `libvidstab.so: cannot open shared object file` | Run `sudo ldconfig`. With a custom install prefix, set `PKG_CONFIG_PATH` while configuring, and `LD_LIBRARY_PATH` while running |

    !!! tip "To use this build without installing it, skip `sudo make install`, and assign the path of the compiled `ffmpeg` to the [`custom_ffmpeg`](../../reference/ffdecoder/params/#custom_ffmpeg) parameter."

On Windows and MacOS, a prebuilt GPL build is easier. See [FFmpeg Installation doc ➶](../../installation/ffmpeg_install/).

&thinsp;

## Caveats

When stabilization isn't possible, FFdecoder logs a warning with the reason, and yields the original frames:

| Not stabilized | Reason |
|---|---|
| FFmpeg without vid.stab | Needs `--enable-gpl --enable-libvidstab` |
| Live and endless sources _(cameras, RTSP, `-loop`, `-stream_loop`)_, and sources without a duration _(e.g. raw `.h264`)_ | The source must be read twice |
| Multiple inputs, and `-filter_complex` | It is unclear which stream to stabilize |
| Invalid vid.stab options | FFmpeg's own error is included in the warning |

!!! danger "Things to keep in mind with `-stabilize`"

    - Your own `-vf` filters run **before** stabilization, in both passes. Never use an endless one _(e.g. `loop=-1`)_, as the first pass never ends.
    - [`-extra_outputs`](../../recipes/advanced/multi_output/#multi-outputs-configurations) are **not** stabilized, as they read the source directly.
    - Network sources are downloaded twice, and `-re` in `-ffprefixes` makes the first pass run in real time.
    - Deinterlace interlaced sources with `"-vf": "bwdif=mode=send_frame"`.
    - vid.stab works with 8-bit frames, so 10-bit sources lose their extra precision.
    - Sources that change resolution midway are decoded in full, but only their last part is stabilized properly, as FFmpeg restarts its filters on each change.

&thinsp;

<!--
External URLs
-->
[ffmpeg]:https://www.ffmpeg.org/
