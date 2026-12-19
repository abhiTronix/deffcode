<!--
===============================================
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
===============================================
-->

# FFdecoder API Parameters 


## **`source`**

This parameter defines the input source (`-i`) for decoding real-time frames.

!!! warning "FFdecoder API will throw `Assertion` if `source` provided is invalid or missing."

!!! danger "FFdecoder API checks for _`video bitrate`_ or _`frame-size` and `framerate`_ in video's metadata to ensure given input `source` has usable video stream available. Thereby, it will throw `ValueError` if it fails to find those parameters."

!!! info "Multiple video inputs are fully supported! Pass a Python list of source strings to natively process multiple media streams simultaneously. A `-filter_complex` or `-map` parameter is required."

**Data-Type:** String or List of Strings.

Its valid input can be one of the following: 

- [x] **Filepath:** _Valid path of the video file, for e.g `"/home/foo.mp4"` as follows:_

    ```python
    # initialize and formulate the decoder with `foo.mp4` source
    decoder = FFdecoder('/home/foo.mp4').formulate()
    ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-video-files/#decoding-video-files)"

- [x] **Image Sequence:** _Valid image sequence such as sequential(`'img%03d.png'`) or glob pattern(`'*.png'`) or single (looping) image as input:_

    
    === "Sequential"

        ??? question "How to start with specific number image?"
        
            You can use `-start_number` FFmpeg parameter if you want to start with specific number image:

            ```python
            # define `-start_number` such as `5`
            ffparams = {"-ffprefixes":["-start_number", "5"]}

            # initialize and formulate the decoder with define parameters
            decoder = FFdecoder('img%03d.png', verbose=True, **ffparams).formulate()
            ```

        ```python
        # initialize and formulate the decoder
        decoder = FFdecoder('img%03d.png').formulate()
        ```

    === "Glob pattern"

        !!! abstract "Bash-style globbing _(`*` represents any number of any characters)_ is useful if your images are sequential but not necessarily in a numerically sequential order."

        !!! warning "The glob pattern is not available on Windows builds."

        ```python
        # define `-pattern_type glob` for accepting glob pattern
        sourcer_params = {"-ffprefixes":["-pattern_type", "glob"]}

        # initialize and formulate the decoder with define parameters
        decoder = FFdecoder('img*.png', verbose=True, **sourcer_params).formulate()
        ```

    === "Single (loop) image"

        ```python
        # define `-loop 1` for looping
        ffparams = {"-ffprefixes":["-loop", "1"]}

        # initialize and formulate the decoder with define parameters
        decoder = FFdecoder('img.jpg', verbose=True, **ffparams).formulate()
        ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-image-sequences/#decoding-image-sequences)"

- [x] **Network Address:** _Valid (`http(s)`, `rtp`, `rstp`, `rtmp`, `mms`, etc.) incoming network stream address such as `'rtsp://xx:yy@192.168.1.ee:fd/av0_0'` as input:_

    ```python
    # define `rtsp_transport` or necessary parameters 
    ffparams = {"-ffprefixes":["-rtsp_transport", "tcp"]}

    # initialize and formulate the decoder with define parameters
    decoder = FFdecoder('rtsp://xx:yy@192.168.1.ee:fd/av0_0', verbose=True, **ffparams).formulate()
    ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-network-streams/#decoding-network-streams)"

- [x] **Camera Device Index:** Valid "device index" or "camera index" of the connected Camera Device. One can easily Capture desired Camera Device in FFdecoder API by specifying its matching index value _(use Sourcer API's [`enumerate_devices`](../../reference/sourcer/#deffcode.sourcer.Sourcer.enumerate_devices) to list them)_ either as **integer** or **string of integer** type to its `source` parameter. For example, for capturing `"0"` index device on :fontawesome-brands-windows: Windows, we can do as follows in FFdecoder API: 

    ??? danger "Requirement for Index based Camera Device Capturing in FFdecoder API"

        - [x] **MUST have appropriate FFmpeg binaries, Drivers, and Softwares installed:**
            
            Internally, DeFFcode APIs achieves Index based Camera Device Capturing by employing some specific FFmpeg demuxers on different platforms(OSes). These platform specific demuxers are as follows:

            | Platform(OS) | Demuxer |
            |:------------:|:-------|
            | :fontawesome-brands-windows: Windows OS|[`dshow`](https://trac.ffmpeg.org/wiki/DirectShow) _(or DirectShow)_ |
            | :material-linux: Linux OS | [`video4linux2`](https://trac.ffmpeg.org/wiki/Capture/Webcam#Linux) _(or its alias `v4l2`)_ |
            | :material-apple: Mac OS | [`avfoundation`](https://ffmpeg.org/ffmpeg-devices.html#avfoundation) |

            **:warning: Important:** Kindly make sure your FFmpeg binaries support these platform specific demuxers as well as system have the appropriate video drivers and related softwares installed.
        - [x] The [`source`](#source) parameter value **MUST be exactly the probed Camera Device index** _(use Sourcer API's [`enumerate_devices`](../../reference/sourcer/#deffcode.sourcer.Sourcer.enumerate_devices) to list them)_.
        - [x] The [`source_demuxer`](#source_demuxer) parameter value  **MUST be either `None`_(also means empty)_ or `"auto"`**. 

    ??? tip "Important Facts related to Camera Device Indexing"
        - [x] **Camera Device indexes are 0-indexed**. So the first device is at `0`, second is at `1`, so on. So if the there are `n` devices, the last device is at `n-1`.
        - [x] **Camera Device indexes can be of either integer** _(e.g. `0`,`1`, etc.)_ or **string of integer** _(e.g. `"0"`,`"1"`, etc.)_ **type**.
        - [x] **Camera Device indexes can be negative** _(e.g. `-1`,`-2`, etc.)_, this means you can also start indexing from the end.
            * For example, If there are three devices: 
                ```python
                {0: 'Integrated Camera', 1: 'USB2.0 Camera', 2: 'DroidCam Source'}
                ```
            * Then, You can specify Positive Indexes and its Equivalent Negative Indexes as follows:

                | Positive Indexes | Equivalent Negative Indexes |
                |:------------:|:-------:|
                | `#!python FFdecoder("0").formulate()`| `#!python FFdecoder("-3").formulate()` |
                | `#!python FFdecoder("1").formulate()`| `#!python FFdecoder("-2").formulate()` |
                | `#!python FFdecoder("2").formulate()`| `#!python FFdecoder("-1").formulate()` |

        !!! warning "Out of Index Camera Device index values will raise `ValueError` in FFdecoder API"

    ```python
    # initialize and formulate the decoder with "0" index source for BGR24 output
    decoder = FFdecoder("0", frame_format="bgr24", verbose=True).formulate()
    ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-camera-devices)"

- [x] **Video Capture Device Name/Path:** Valid video capture device's name _(e.g. `"USB2.0 Camera"`)_ or its path _(e.g. `"/dev/video0"` on linux)_ or its index _(e.g. `"0"`)_ as input  w.r.t [`source_demuxer`](#source_demuxer) parameter value in use. For example, for capturing `"USB2.0 Camera"` named device with `dshow` source demuxer on :fontawesome-brands-windows: Windows, we can do as follows in FFdecoder API: 

    ??? tip "Identifying and Specifying Device name/path/index and suitable Demuxer on different OSes"

        === ":fontawesome-brands-windows: Windows"

            Windows OS users can use the [dshow](https://trac.ffmpeg.org/wiki/DirectShow) (DirectShow) to list video input device which is the preferred option for Windows users. You can refer following steps to identify and specify your input video device's name:

            - [x] **Identify Video Devices:** You can locate your video device's name _(already connected to your system)_ using `dshow` as follows:

                ```sh
                c:\> ffmpeg.exe -list_devices true -f dshow -i dummy
                
                ffmpeg version N-45279-g6b86dd5... --enable-runtime-cpudetect
                  libavutil      51. 74.100 / 51. 74.100
                  libavcodec     54. 65.100 / 54. 65.100
                  libavformat    54. 31.100 / 54. 31.100
                  libavdevice    54.  3.100 / 54.  3.100
                  libavfilter     3. 19.102 /  3. 19.102
                  libswscale      2.  1.101 /  2.  1.101
                  libswresample   0. 16.100 /  0. 16.100
                [dshow @ 03ACF580] DirectShow video devices
                [dshow @ 03ACF580]  "Integrated Camera"
                [dshow @ 03ACF580]  "USB2.0 Camera"
                [dshow @ 03ACF580] DirectShow audio devices
                [dshow @ 03ACF580]  "Microphone (Realtek High Definition Audio)"
                [dshow @ 03ACF580]  "Microphone (USB2.0 Camera)"
                dummy: Immediate exit requested
                ```

            - [x] **Specify Video Device's name:** Then, you can specify and initialize your located Video device's name in FFdecoder API as follows:

                ```python
                # initialize and formulate the decoder with "USB2.0 Camera" source for BGR24 output
                decoder = FFdecoder("USB2.0 Camera", source_demuxer="dshow", frame_format="bgr24", verbose=True).formulate()
                ```

            - [x] **[OPTIONAL] Specify Video Device's index along with name:** If there are multiple Video devices with similar name, then you can use `-video_device_number` parameter to specify the arbitrary index of the particular device. For instance, to open second video device with name `"Camera"` you can do as follows:

                ```python
                # define video_device_number as 1 (numbering start from 0)
                ffparams = {"-ffprefixes":["-video_device_number", "1"]}

                # initialize and formulate the decoder with "Camera" source for BGR24 output
                decoder = FFdecoder("Camera", source_demuxer="dshow", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

        === ":material-linux: Linux"

            Linux OS users can use the [`video4linux2`](https://trac.ffmpeg.org/wiki/Capture/Webcam#Linux) _(or its alias `v4l2`)_ to list to all capture video devices such as from an USB webcam. You can refer following steps to identify and specify your capture video device's path:

            - [x] **Identify Video Devices:** Linux systems tend to automatically create file device node/path when the device _(e.g. an USB webcam)_ is plugged into the system, and has a name of the kind `'/dev/videoN'`, where `N` is a index associated to the device. To get the list of all available file device node/path on your Linux machine, you can use the `v4l-ctl` command.

                !!! tip "You can use `#!sh sudo apt install v4l-utils` APT command to install `v4l-ctl` tool on Debian-based Linux distros."

                ```sh
                $ v4l2-ctl --list-devices

                USB2.0 PC CAMERA (usb-0000:00:1d.7-1):
                        /dev/video1

                UVC Camera (046d:0819) (usb-0000:00:1d.7-2):
                        /dev/video0
                ```

            - [x] **Specify Video Device's path:** Then, you can specify and initialize your located Video device's path in FFdecoder API as follows:

                ```python
                # initialize and formulate the decoder with "/dev/video0" source for BGR24 output
                decoder = FFdecoder("/dev/video0", source_demuxer="v4l2", frame_format="bgr24", verbose=True).formulate()
                ```

            - [x] **[OPTIONAL] Specify Video Device's additional specifications:** You can also specify additional specifications _(such as pixel format(s), video format(s), framerate, and frame dimensions)_ supported by your Video Device as follows:

                !!! tip "You can use `#!sh ffmpeg -f v4l2 -list_formats all -i /dev/video0` terminal command to list available specifications."

                ```python
                # define video device specifications
                ffparams = {"-ffprefixes":["-framerate", "25", "-video_size", "640x480"]}

                # initialize and formulate the decoder with "/dev/video0" source for BGR24 output
                decoder = FFdecoder("/dev/video0", source_demuxer="v4l2", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

        === ":material-apple: MacOS"

            MacOS users can use the [AVFoundation](https://ffmpeg.org/ffmpeg-devices.html#avfoundation) to list input devices and is the currently recommended framework by Apple for streamgrabbing on Mac OSX-10.7 (Lion) and later as well as on iOS. You can refer following steps to identify and specify your capture video device's name or index on MacOS/OSX machines:

            !!! note "QTKit is also available for streamgrabbing on Mac OS X 10.4 (Tiger) and later, but has been marked deprecated since OS X 10.7 (Lion) and may not be available on future releases."


            - [x] **Identify Video Devices:** Then, You can locate your Video device's name and index using `avfoundation` as follows:

                ```sh
                $ ffmpeg -f avfoundation -list_devices true -i ""

                ffmpeg version N-45279-g6b86dd5... --enable-runtime-cpudetect
                  libavutil      51. 74.100 / 51. 74.100
                  libavcodec     54. 65.100 / 54. 65.100
                  libavformat    54. 31.100 / 54. 31.100
                  libavdevice    54.  3.100 / 54.  3.100
                  libavfilter     3. 19.102 /  3. 19.102
                  libswscale      2.  1.101 /  2.  1.101
                  libswresample   0. 16.100 /  0. 16.100
                [AVFoundation input device @ 0x7f8e2540ef20] AVFoundation video devices:
                [AVFoundation input device @ 0x7f8e2540ef20] [0] FaceTime HD camera (built-in)
                [AVFoundation input device @ 0x7f8e2540ef20] [1] Capture screen 0
                [AVFoundation input device @ 0x7f8e2540ef20] AVFoundation audio devices:
                [AVFoundation input device @ 0x7f8e2540ef20] [0] Blackmagic Audio
                [AVFoundation input device @ 0x7f8e2540ef20] [1] Built-in Microphone
                ```


            - [x] **Specify Video Device's name or index:** Then, you can specify and initialize your located Video device in FFdecoder API using its either the name or the index shown in the device listing:

                === "Using device's index"

                    ```python
                    # initialize and formulate the decoder with `1` index source for BGR24 output
                    decoder = FFdecoder("1", source_demuxer="avfoundation", frame_format="bgr24", verbose=True).formulate()
                    ```

                === "Using device's name"

                    When specifying device's name, abbreviations using just the beginning of the device name are possible. Thus, to capture from a device named "Integrated iSight-camera" just "Integrated" is sufficient:

                    ```python
                    # initialize and formulate the decoder with "Integrated iSight-camera" source for BGR24 output
                    decoder = FFdecoder("Integrated", source_demuxer="avfoundation", frame_format="bgr24", verbose=True).formulate()
                    ```

            - [x] **[OPTIONAL] Specify Default Video device:** You can also use the default device which is usually the first device in the listing by using "default" as source:

                ```python
                # initialize and formulate the decoder with "default" source for BGR24 output
                decoder = FFdecoder("default", source_demuxer="avfoundation", frame_format="bgr24", verbose=True).formulate()
                ```

        !!! fail "If these steps doesn't work for you then reach us out on [Gitter ➶][gitter] Community channel"


    ```python
    # initialize and formulate the decoder with "USB2.0 Camera" source for BGR24 output
    decoder = FFdecoder("USB2.0 Camera", source_demuxer="dshow", frame_format="bgr24", verbose=True).formulate()
    ```

    !!! example "Related usage recipe :material-pot-mix: can found [here ➶](../../recipes/advanced/decode-live-feed-devices/#capturing-and-previewing-frames-from-a-webcam-using-custom-demuxer)"

- [x] **Screen Capturing/Recording:** Valid screen capture device's name _(e.g. `"desktop"`)_ or its index _(e.g. `":0.0"`)_ as input w.r.t [`source_demuxer`](#source_demuxer) parameter value in use. You can also specify additional specifications _(such as limiting capture area to a region, setting capturing coordinates, whether to capture mouse pointer and clicks etc.)_. For example, for capturing `"0:"` indexed device with `avfoundation` source demuxer on :material-apple: MacOS along with mouse pointer and clicks, we can do as follows in FFdecoder API: 

    ??? tip "Specifying suitable Parameter(s) and Demuxer for Capturing your Desktop on different OSes"

        === ":fontawesome-brands-windows: Windows"

            Windows OS users can use the [gdigrab](https://ffmpeg.org/ffmpeg-devices.html#gdigrab) to grab video from the Windows screen. You can refer following steps to specify source for capturing different regions of your display:

            !!! fail "For Windows OS users [`dshow`](https://github.com/rdp/screen-capture-recorder-to-video-windows-free) is also available for grabbing frames from your desktop. But it is highly unreliable and don't works most of the times."

            - [x] **Capturing entire desktop:** For capturing all your displays as one big contiguous display, you can specify source, suitable parameters and demuxers in FFdecoder API as follows:

                ```python
                # define framerate
                ffparams = {"-framerate": "30"}

                # initialize and formulate the decoder with "desktop" source for BGR24 output
                decoder = FFdecoder("desktop", source_demuxer="gdigrab", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

            - [x] **Capturing a region:** If you want to limit capturing to a region, and show the area being grabbed, you can specify source and suitable parameters in FFdecoder API as follows:

                !!! info "`x_offset` and `y_offset` specify the offsets of the grabbed area with respect to the top-left border of the desktop screen. They default to `0`. "

                ```python
                # define suitable parameters
                ffparams = {
                    "-framerate": "30", # input framerate
                    "-ffprefixes": [
                        "-offset_x", "10", "-offset_y", "20", # grab at position 10,20
                        "-video_size", "640x480", # frame size
                        "-show_region", "1", # show only region
                    ],
                }

                # initialize and formulate the decoder with "desktop" source for BGR24 output
                decoder = FFdecoder("desktop", source_demuxer="gdigrab", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

        === ":material-linux: Linux"

            Linux OS users can use the [x11grab](https://ffmpeg.org/ffmpeg-devices.html#x11grab) to capture an X11 display. You can refer following steps to specify source for capturing different regions of your display:

            !!! note "For X11 display, the source input has the syntax: `"display_number.screen_number[+x_offset,y_offset]"`."

            - [x] **Capturing entire desktop:** For capturing all your displays as one big contiguous display, you can specify source, suitable parameters and demuxers in FFdecoder API as follows:

                ```python
                # define framerate
                ffparams = {"-framerate": "30"}

                # initialize and formulate the decoder with ":0.0" desktop source for BGR24 output
                decoder = FFdecoder(":0.0", source_demuxer="x11grab", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

            - [x] **Capturing a region:** If you want to limit capturing to a region, and show the area being grabbed, you can specify source and suitable parameters in FFdecoder API as follows:

                !!! info "`x_offset` and `y_offset` specify the offsets of the grabbed area with respect to the top-left border of the X11 screen. They default to `0`. "

                ```python
                # define suitable parameters
                ffparams = {
                    "-framerate": "30", # input framerate
                    "-ffprefixes": [
                        "-video_size", "1024x768", # frame size
                    ],
                }

                # initialize and formulate the decoder with ":0.0" desktop source(starting with the upper-left corner at x=10, y=20) 
                # for BGR24 output
                decoder = FFdecoder(":0.0+10,20", source_demuxer="x11grab", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

        === ":material-apple: MacOS"

            MacOS users can use the [AVFoundation](https://ffmpeg.org/ffmpeg-devices.html#avfoundation) to list input devices and is the currently recommended framework by Apple for stream capturing on Mac OSX-10.7 (Lion) and later as well as on iOS. You can refer following steps to identify and specify your capture video device's name or index on MacOS/OSX machines:

            !!! note "QTKit is also available for stream capturing on Mac OS X 10.4 (Tiger) and later, but has been marked deprecated since OS X 10.7 (Lion) and may not be available on future releases."


            - [x] **Identify Video Devices:**  You can enumerate all the available input devices including screens ready to be captured using `avfoundation` as follows:

                ```sh
                $ ffmpeg -f avfoundation -list_devices true -i ""

                ffmpeg version N-45279-g6b86dd5... --enable-runtime-cpudetect
                  libavutil      51. 74.100 / 51. 74.100
                  libavcodec     54. 65.100 / 54. 65.100
                  libavformat    54. 31.100 / 54. 31.100
                  libavdevice    54.  3.100 / 54.  3.100
                  libavfilter     3. 19.102 /  3. 19.102
                  libswscale      2.  1.101 /  2.  1.101
                  libswresample   0. 16.100 /  0. 16.100
                [AVFoundation input device @ 0x7f8e2540ef20] AVFoundation video devices:
                [AVFoundation input device @ 0x7f8e2540ef20] [0] FaceTime HD camera (built-in)
                [AVFoundation input device @ 0x7f8e2540ef20] [1] Capture screen 0
                [AVFoundation input device @ 0x7f8e2540ef20] AVFoundation audio devices:
                [AVFoundation input device @ 0x7f8e2540ef20] [0] Blackmagic Audio
                [AVFoundation input device @ 0x7f8e2540ef20] [1] Built-in Microphone
                ```


            - [x] **Capturing entire desktop:** Then, you can specify and initialize your located screens in FFdecoder API using its index shown:

                ```python
                # initialize and formulate the decoder with `0:` index desktop screen for BGR24 output
                decoder = FFdecoder("0:", source_demuxer="avfoundation", frame_format="bgr24", verbose=True).formulate()
                ```

            - [x] **[OPTIONAL] Capturing mouse:** You can also specify additional specifications to capture the mouse pointer and screen mouse clicks as follows:

                ```python
                # define specifications
                ffparams = {"-ffprefixes":["-capture_cursor", "1", "-capture_mouse_clicks", "0"]}

                # initialize and formulate the decoder with "0:" source for BGR24 output
                decoder = FFdecoder("0:", source_demuxer="avfoundation", frame_format="bgr24", verbose=True, **ffparams).formulate()
                ```

        !!! fail "If these steps doesn't work for you then reach us out on [Gitter ➶][gitter] Community channel"

    ```python
    # define specifications
    ffparams = {"-ffprefixes":["-capture_cursor", "1", "-capture_mouse_clicks", "0"]}

    # initialize and formulate the decoder with "0:" source for BGR24 output
    decoder = FFdecoder("0:", source_demuxer="avfoundation", frame_format="bgr24", verbose=True, **ffparams).formulate()
    ```

    !!! example "Related usage recipe :material-pot-mix: can found [here ➶](../../recipes/advanced/decode-live-feed-devices/#capturing-and-previewing-frames-from-your-desktop)"


- [x] **Virtual Sources:** Valid filtergraph to use as input with [`lavfi`](http://underpop.online.fr/f/ffmpeg/help/lavfi.htm.gz) _(**Libavfilter** input virtual device)_ source that reads data from the open output pads of a libavfilter filtergraph. For example, for generating and decoding [Mandelbrot](https://en.wikipedia.org/wiki/Mandelbrot_set) graph of `1280x720` frame size and `30` framerate using `lavfi` input virtual device, we can do as follows in FFdecoder API: 

    ```python
    # initialize and formulate the decoder with "mandelbrot" source of
    # `1280x720` frame size and `30` framerate for BGR24 output
    decoder = FFdecoder(
        "mandelbrot=size=1280x720:rate=30",
        source_demuxer="lavfi",
        frame_format="bgr24",
    ).formulate()
    ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/advanced/decode-live-virtual-sources/#decoding-live-virtual-sources)"


&nbsp;


## **`source_demuxer`** 

This parameter specifies the demuxer(`-f`) for the input source _(such as `dshow`, `v4l2`, `gdigrab` etc.)_ to support Live Feed Devices, `lavfi` _(Libavfilter input virtual device)_ that reads data from the open output pads of a libavfilter filtergraph, and  

!!! warning "Any invalid or unsupported value to `source_demuxer` parameter value will raise `Assertion` error!"

!!! tip "Use `#!sh ffmpeg -demuxers` terminal command to lists all FFmpeg supported demuxers."

??? info "Specifying `source_demuxer` for Index based Camera Device Capturing in FFdecoder API"
    
    For enabling Index based Camera Device Capturing in FFdecoder API, the `source_demuxer` parameter value  **MUST be either `None`_(also means empty)_ or `"auto"`:**
    
    === "`source_demuxer=None` _(Default and Recommended)_"
        ```python
        # initialize and formulate the decoder with "0" index source for BGR24 output
        decoder = FFdecoder("0", frame_format="bgr24").formulate()
        ```
    === "`source_demuxer="auto"`"
        ```python
        # initialize and formulate the decoder with "0" index source for BGR24 output
        decoder = FFdecoder("0", source_demuxer="auto, frame_format="bgr24").formulate()
        ```

    !!! example "Related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-camera-devices)"


**Data-Type:** String or List of Strings (if `source` is a list, you can pass a list of identical length mapping demuxers to corresponding sources).

**Default Value:** Its default value is `None`.

**Usage:**

```python
# initialize and formulate the decoder with `dshow` demuxer
decoder = FFdecoder("foo.mp4", source_demuxer="dshow").formulate()
```


&nbsp; 


## **`frame_format`** 

This parameter select the pixel format for output video frames _(such as `gray` for grayscale output)_.

??? note "Any invalid or unsupported value to `frame_format` parameter will discarded!"

    Any improper `frame_format` parameter value _(i.e. either `null`(special-case), undefined, or invalid type)_ , then `-pix_fmt` FFmpeg parameter value in Decoding pipeline uses `output_frames_pixfmt` metadata property extracted from Output Stream _(only available when filters are defined)_, if its frames can be used as-is: gray or packed RGB formats _(such as `gray`, `bgr24`, `rgba`)_, or YUV/NV formats with `-enforce_cv_patch`/`-extract_luma` enabled. Otherwise, API finally defaults to **Default pixel-format**[^1] _(calculated variably)_.

    !!! info "Most filters _(such as `hflip`, `scale`)_ output the source pixel-format _(e.g. planar `yuv420p`)_, so frames stay `rgb24` with them. Use a `format` filter _(e.g. `-vf format=gray`)_ or `frame_format` parameter to choose another one."

??? info "Use `#!py3 frame_format="null"` to manually discard `-pix_fmt` FFmpeg parameter entirely from Decoding pipeline."

    This feature allows users to manually skip `-pix_fmt` FFmpeg parameter in Decoding pipeline, essentially for using only `format` ffmpeg filter values instead, or even better let FFmpeg itself choose the best available output frame pixel-format for the given source.

    !!! note "YUV/NV frames FFmpeg outputs this way _(e.g. with `-vf format=nv12`)_ are always patched whole, as with [`-enforce_cv_patch`](#b-exclusive-parameters)."


**Data-Type:** String

**Default Value:** Its default value is **Default pixel-format**[^1] _(calculated variably)_.

**Usage:**


```python
# initialize and formulate the decoder for grayscale frames
decoder = FFdecoder("foo.mp4", frame_format="gray").formulate()
```

!!! tip "Use `#!sh ffmpeg -pix_fmts` terminal command to lists all FFmpeg supported pixel formats."

!!! example "Various Pixel formats related usage recipes :material-pot-steam: can found [here ➶](../../recipes/basic/decode-video-files/#capturing-and-previewing-bgr-frames-from-a-video-file)"

&nbsp; 

## **`custom_ffmpeg`**

This parameter can be used to manually assigns the system _file-path/directory_ where the custom or downloaded FFmpeg executable is located.

!!! danger "Breaking change in DeFFcode `v0.3.1`: FFmpeg is no longer auto-downloaded on Windows :fontawesome-brands-windows:"

    If custom FFmpeg executable binary _file-path/directory_ is not assigned through `custom_ffmpeg` parameter, then FFdecoder API uses FFmpeg from the system `PATH` on every OS, including Windows. It ==never downloads FFmpeg==, and throws **RuntimeError** if no valid FFmpeg is found. More information can be found [here ➶](../../installation/ffmpeg_install.md#windows-ffmpeg-installation).

    The `-ffmpeg_download_path` parameter is deprecated, and ignored with a warning.

!!! warning "If binaries were not found at the manually specified path, DeFFcode APIs will throw **RuntimeError**!"

**Data-Type:** String

**Default Value:** Its default value is `None`.

**Usage:**

```python
# If ffmpeg executables are located at "/foo/foo1/ffmpeg"
FFdecoder("foo.mp4", custom_ffmpeg="/foo/foo1/ffmpeg").formulate()
```

&nbsp;


## **`verbose`**

This parameter enables verbose logs _(if `True`)_, essential for debugging. 

!!! info "URL credentials _(`user:pass@`)_ are removed from every DeFFcode log message, in both console and `DEFFCODE_LOGFILE` modes, since DeFFcode `v0.3.1`."

    FFmpeg's own output, which FFmpeg prints directly to the terminal when `verbose=True`, is not filtered, and may still show them.

**Data-Type:** Boolean

**Default Value:** Its default value is `False`.

**Usage:**

```python
# initialize and formulate decoder with verbose logs
FFdecoder("foo.mp4", verbose=True).formulate()
```

&nbsp; 


## **`ffparams`**

This dictionary parameter accepts all [supported parameters](#supported-parameters) formatted as its attributes:

**Data-Type:** Dictionary

**Default Value:** Its default value is `{}`.

### Supported Parameters

#### A. FFmpeg Parameters 

> Almost any FFmpeg parameter _(supported by installed FFmpeg)_  can be passed as dictionary attributes in `ffparams` parameter.

Let's assume we want to `00:00:01.45`_(or 1045msec)_ in time and decode one single frame from given source _(say `foo.mp4`)_ in FFdecoder API, then we can assign required FFmpeg parameters as dictionary attributes as follows:

!!! danger "Kindly read [**FFmpeg Docs**](https://ffmpeg.org/documentation.html) carefully before passing any additional values to `ffparams` parameter. Wrong invalid values may result in undesired errors or no output at all."

!!! alert "All FFmpeg parameters are case-sensitive. Remember to double check every parameter if any error(s) occurred."

```python
# define the FFmpeg parameter to seek to 00:00:01.45(or 1s and 45msec)
# in time and get one single frame
ffparams = {"-ss": "00:00:01.45", "-frames:v": 1}

# initialize and formulate decoder with suitable source and FFmpeg params
decoder = FFdecoder("foo.mp4", verbose=True, **ffparams).formulate()
```

&thinsp;

#### B. Exclusive Parameters

> In addition to FFmpeg parameters, FFdecoder API also supports few Exclusive Parameters to allow users to flexibly change its internal pipeline, properties, and handle some special FFmpeg parameters _(such as repeated `map`)_ that cannot be assigned via. python dictionary. 

These parameters are discussed below:

* **`-vcodec`** _(str)_ : This attribute works similar to `-vcodec` FFmpeg parameter for specifying supported decoders that are compiled with FFmpeg in use. If not specified, it's value is derived from source video metadata. Its usage is as follows: 

    !!! tip "Use `#!sh ffmpeg -decoders` terminal command to lists all FFmpeg supported decoders."

    ??? info "Use `#!py3 {"-vcodec":None}` in ffparams to discard `-vcodec` FFmpeg parameter entirely from Decoding pipeline."

        This feature allows users to manually skip `-vcodec` FFmpeg parameter in Decoding pipeline, for letting FFmpeg itself choose the best available video decoder for the given source.

    ```python
    # define suitable parameter
    ffparams = {"-vcodec": "h264"} # set decoder to `h264`
    ```

&ensp;


* **`-framerate`** _(float/int)_ : This attribute works similar to `-framerate` FFmpeg parameter for generating video-frames at specified framerate. If not specified, it calculated from video metadata. Its usage is as follows: 

    ??? note "Any invalid or unsupported value to `-framerate` attribute will discarded!"

        !!! alert "The `output_frames_framerate` metadata property is only available when FFmpeg filters via. `-vf` or `-filter_complex` are manually defined."

        Any improper `-framerate` parameter value _(i.e. either `null`(special-case), undefined, or invalid type)_ , then `-framerate/-r` FFmpeg parameter value in Decoding pipeline uses `output_frames_framerate` metadata property extracted from Output Stream. Thereby, in case if no valid `output_framerate`  metadata property is found, then API finally defaults to `source_video_framerate` metadata property extracted from Input Source Stream.

        !!! fail "In case neither `output_framerate` nor `source_video_framerate` valid metadata properties are found, then `RuntimeError` is raised."

    ??? info "Use `#!py3 {"-framerate":"null"}` in ffparams to discard `-framerate/-r` FFmpeg parameter entirely from Decoding pipeline."

        This feature allows users to manually skip `-framerate/-r` FFmpeg parameter in Decoding pipeline, essentially for using only `fps` filter values, or even better, let FFmpeg itself choose the best available output framerate for the given source.

    ```python
    # define suitable parameter
    ffparams = {"-framerate": 60.0} # set input video source framerate to 60fps
    ```

&ensp;

* **`-custom_resolution`** _(tuple/list)_ : This attribute sets the custom resolution/size of the output frames. Its value can either be a **tuple** (`(width,height)`) or a **list** (`[width, height]`). If not specified, it calculated from video metadata. Its usage is as follows: 

    ??? note "Any invalid or unsupported value to `-custom_resolution` attribute will discarded!"

        !!! alert "The `output_frames_resolution` metadata property is only available when FFmpeg filters via. `-vf` or `-filter_complex` are manually defined."

        Any improper `-custom_resolution` parameter value _(i.e. either `null`(special-case), undefined, or invalid type)_ , then output frames resolution in Decoding pipeline uses `output_frames_resolution` metadata property extracted from Output Stream, as filters' own output _(without `-s/-size` FFmpeg parameter, which would add a second scaler degrading quality)_. Thereby, in case if no valid `output_frames_resolution`  metadata property is found, then API finally defaults to `source_video_resolution` metadata property extracted from Input Source Stream, via `-s/-size` FFmpeg parameter.

        !!! info "For ±90° rotated sources _(e.g. phone portrait videos)_, FFmpeg auto-rotates frames upright, so `source_video_resolution` is swapped _(e.g. `1280x720` → `720x1280`)_ for output frames. Add `-noautorotate` to `-ffprefixes` to keep the coded orientation."

        !!! warning "For sources changing resolution mid-stream _(e.g. adaptive live streams)_ with filters of relative size _(e.g. `-vf scale=iw/2:-1`)_, define `-custom_resolution` to keep output frames size fixed."

        !!! fail "In case neither `output_frames_resolution` nor `source_video_resolution` valid metadata properties are found, then `RuntimeError` is raised."

    ??? info "Use `#!py3 {"-custom_resolution":"null"}` in ffparams to discard `-size/-s` FFmpeg parameter entirely from Decoding pipeline."

        This feature allows users to manually skip `-size/-s` FFmpeg parameter in Decoding pipeline, essentially for using only `fps` filter values, or even better, let FFmpeg itself choose the best available output frames resolution for the given source.
    
    ```python
    # define suitable parameter
    ffparams = {"-output_dimensions": (1280,720)} # to produce a 1280x720 resolution/scale output video
    ```

&ensp;

* **`-ffprefixes`** _(list)_: This attribute sets the special FFmpeg parameters that generally occurs at the very beginning _(such as `-re`)_ before input (`-i`) source. The FFmpeg parameters defined with this attribute can repeated more than once and maintains its original order in the FFmpeg command. Its value can be of datatype **`list`** only and its usage is as follows: 

    ??? info "Difference from  `-clones` parameter"

        The `-clones` and `-ffprefixes` parameters even tho fundamentally work the same, they're meant to serve at different positions in the FFmpeg command. Normally, FFdecoder API pipeline looks something like following with these parameters in place:

        ```sh
        ffmpeg {{-ffprefixes FFmpeg params}} -vcodec h264 -i foo.mp4 -pix_fmt rgb24 -s 1280x720 -framerate 25.0 {{-clones FFmpeg params}} -f rawvideo - {{-extra_outputs FFmpeg params}}
        ```

    !!! tip "Turn on [`verbose`](#verbose) parameter _(`verbose = True`)_ to see the FFmpeg command that is being executed in FFdecoder's pipeline. This helps you debug/address any issues and make adjustments accordingly."
        
    ```python
    # define suitable parameter
    ffparams = {"-ffprefixes": ['-re']} # executes as `ffmpeg -re <rest of command>`
    ```

    !!! info "Multi-input mode: per-source list-of-lists"
        When [`source`](#source) is a list, `-ffprefixes` must be a **list of per-input lists** with one entry per source (in the same order). Flat lists are rejected as ambiguous, and a length mismatch raises `ValueError`.

        ```python
        # source[0] gets `-re`; source[1] gets `-stream_loop -1`
        ffparams = {
            "-ffprefixes": [["-re"], ["-stream_loop", "-1"]],
            "-filter_complex": "hstack=inputs=2",  # required for multi-input
        }
        ```

        Use an empty inner list (`[]`) for any input that needs no prefix. See the [Multi-Input Source Configurations recipe ➶](../../recipes/advanced/multi_input/#multi-input-source-configurations) for full examples.

&ensp;

* **`-clones`** _(list)_:  This attribute sets the special FFmpeg parameters after that are repeated more than once or occurs in a specific order _(that cannot be altered)_ in the FFmpeg command. Its value can be of datatype **`list`** only and its usage is as follows: 

    !!! tip "Turn on [`verbose`](#verbose) parameter _(`verbose = True`)_ to see the FFmpeg command that is being executed in FFdecoder's pipeline. This helps you debug/address any issues and make adjustments accordingly."

    ```python
    # define suitable parameter
    ffparams = {"-clones": ['-map', '0:v:0', '-map', '1:a?']} 
    
    # NOTE: Will be format as `ffmpeg -vcodec -i foo.mp4 -pix_fmt rgb24 -s 1280x720 -framerate 25.0 -map 0:v:0 -map 1:a -f rawvideo -`
    ```

&ensp;

* **`-extra_outputs`** _(list)_: This attribute sets additional FFmpeg outputs _(files, network streams, `tee` muxer, etc.)_ that are generated from the **same** FFmpeg pipeline alongside the decoded frames. Its values are appended verbatim **after** the rawvideo pipe output (`-f rawvideo -`), so its output options never affect the frames delivered to Python. Its value can be of datatype **`list`** only _(nested lists/dicts are discarded with a warning)_, and its usage is as follows:

    ```sh
    ffmpeg ... -i foo.mp4 -pix_fmt rgb24 -s 1280x720 -framerate 25.0 -f rawvideo - {{-extra_outputs FFmpeg params}}
    ```

    !!! tip "Turn on [`verbose`](#verbose) parameter _(`verbose = True`)_ to see the FFmpeg command that is being executed in FFdecoder's pipeline. This helps you debug/address any issues and make adjustments accordingly."

    !!! warning "Always add `-y` _(overwrite)_ to `-extra_outputs`, otherwise an existing output file makes FFmpeg exit on its overwrite prompt, and **no frames** are decoded."

    !!! danger "If any extra output fails _(e.g. invalid path or unreachable server)_, FFmpeg aborts the **whole** pipeline including frame decoding. Use the `tee` muxer with `[onfail=ignore]` for fragile outputs."

    !!! info "Frames reach Python until the rawvideo pipe ends, or user-defined `-frames:v` count is reached, even if an extra output _(e.g. a `tpad` filter or live stream)_ keeps FFmpeg running. Call `terminate()` to stop it."

    ```python
    # define suitable parameter
    ffparams = {
        "-filter_complex": "[0:v]split=2[main][rec];[main]scale=640:-2[main]",
        "-map": "[main]",  # decoded frames
        "-extra_outputs": ["-y", "-map", "[rec]", "-map", "0:a?", "-c:v", "libx264", "-c:a", "aac", "recording.mp4"],
    }
    ```

    See the [Multi-Outputs Configurations recipe ➶](../../recipes/advanced/multi_output/#multi-outputs-configurations) for more examples.

&ensp;

* **`-custom_sourcer_params`** _(dict)_ :  This attribute assigns all [**Exclusive Parameter**](../sourcer/params/#exclusive-parameters) meant for Sourcer API's `sourcer_params` dictionary parameter directly through FFdecoder API. Its usage is as follows: 
    
    ```python
    # define suitable parameter meant for `sourcer_params`
    ffparams = {"-custom_sourcer_params": {"-force_validate_source": True}}
    ```

&ensp;

* **`-default_stream_indexes`** _(list/tuple)_ : This attribute assign value directly to `default_stream_indexes` parameter in Sourcer API's [`probe_stream()`](../../reference/sourcer/#deffcode.sourcer.Sourcer.probe_stream) method for selecting specific video and audio stream index in case of multiple ones. Value can be of format: `(int,int)` or `[int,int]` as follows:
    
    ```python
    # define suitable parameter meant for `probe_stream()` method
    ffparams = {"-default_stream_indexes": (0,1)} # ("0th video stream", "1st audio stream")
    ```

    Indexes are **per stream type** _(same as FFmpeg's `0:v:N`/`0:a:N` specifiers)_, not the absolute `Stream #0:N`. Out-of-range values fall back to stream `0` with a warning. For a single source, FFdecoder keeps the **decoded** stream in sync with the stream its metadata describes:

    - A video index `N` decodes that stream via `-map 0:v:N` _(unless `-map` or `-filter_complex` is defined)_.
    - A plain `-map 0:v:N` _(or optional `0:v:N?`)_ sets the video index to `N` as well.
    - A `-filter_complex` using a single `[0:v:N]` input _(e.g. `[0:v:1]hflip`, with `[0:v]` as stream `0`)_ sets the video index to `N` as well, so framerate, frame count and decoder follow that stream.
    - Such a mapped stream wins over a conflicting video index.
    - If the source has several video streams and none is selected, the **first real video stream** is decoded, instead of the stream FFmpeg would auto-select _(e.g. the highest HLS rendition, or the one with `default` disposition)_. Cover art _(attached pictures)_ is skipped. A warning is logged if more than one real video stream remains. An explicit `(0, x)` index can't be told apart from the default and still warns; use `-map 0:v:0` to select stream `0` silently.
    - Single-stream sources are left unmapped. Selecting a stream costs no extra probing, except with `-vf`, where the probe must measure the filtered size of the selected stream.

    !!! tip "The number of embedded video streams is available as the `source_video_streams` metadata key, and the indexes of cover art streams among them as `source_video_attached_pics`."

    !!! warning "Before `v0.3.0`, this parameter only changed the reported metadata, and FFmpeg decoded the stream it auto-selected. There, pass both `-default_stream_indexes` and `-map 0:v:N`."

    !!! danger "A thumbnail stored as a regular video **track** _(not flagged as attached picture)_ is indistinguishable from video. If it comes first, unselected sources decode just that image, so select the real video stream explicitly."

    !!! example "Multi-stream usage recipe :material-pot-steam: can found [here ➶](../../recipes/basic/decode-video-files/#decoding-a-specific-video-stream-from-a-multi-stream-file)"

&ensp;

* **`-enforce_cv_patch`** _(bool)_ : This attribute can be enabled(`True`) for patching YUV pixel-formats _(such as `YUV420p`, `yuv444p`, `NV12`, `NV21` etc.)_ frames to be seamless compatibility with OpenCV APIs such as `imshow()`, `write()` etc. Frames are 2D ndarrays of all planes stacked vertically, i.e. `(H*3/2, W)` for 4:2:0 _(e.g. `yuv420p`, `nv12`)_, `(H*2, W)` for 4:2:2 and `(H*3, W)` for 4:4:4 ones, with `uint16` dtype for 9 to 16-bit ones _(e.g. `yuv420p10le`)_. It can be used as follows:

    !!! warning "As of now, only planar and semi-planar YUV pixel-formats _(starting with `yuv`, `nv`, or `p0`/`p2`/`p4` such as `p010le`)_ are supported. OpenCV's `cvtColor()` converts 8-bit 4:2:0 ones only _(e.g. `cv2.COLOR_YUV2BGR_I420` for `yuv420p`)_, other ones need splitting the planes manually."
    
    ```python
    # define suitable parameter
    ffparams = {"-enforce_cv_patch": True} # enables OpenCV patch for YUV frames
    ```

    !!! example "YUV pixel-formats usage recipe :material-pot-steam: can found [here ➶](../../recipes/basic/decode-video-files/#playing-with-any-other-ffmpeg-pixel-formats)"

&ensp;

* **`-extract_luma`** _(bool)_ : This attribute can be enabled(`True`) to directly extract the **Luma (Y) plane** as a 2D grayscale `(H, W)` ndarray from planar and semi-planar YUV pixel-format streams of any chroma subsampling and bit-depth _(such as `yuv420p`, `yuv422p`, `yuv444p`, `nv12`, `nv21`, `yuv420p10le`, `p010le` etc.)_, with `uint16` dtype for 9 to 16-bit ones. This is the **fastest path to grayscale** available in FFdecoder — the Y plane sits uncompressed at the top of every YUV/NV bytestream, so no colorspace conversion runs either in FFmpeg or in Python; the decoder just slices it out. It can be used as follows:

    !!! warning "As of now, this flag is only applied when `frame_format` resolves to a pixel-format starting with `yuv`, `nv`, or `p0`/`p2`/`p4` _(such as `p010le`, whose 10-bit values are stored in high bits, i.e. `frame >> 6` gives them)_. For other pixel-formats, the flag is ignored and the default reshape path is used."

    !!! tip "Pair with [Performance Mode ➶](../../recipes/basic/decode-video-files/#playing-with-any-other-ffmpeg-pixel-formats) via `frame_format=\"yuv420p\"` for the fastest RAW-to-grayscale pipeline. Takes precedence over `-enforce_cv_patch` when both are enabled."

    ```python
    # define suitable parameter
    ffparams = {"-extract_luma": True} # direct Y-plane (grayscale) extraction
    ```

&ensp;

* **`-extract_metadata`** _(bool)_: This attribute can be enabled(`True`) to activate **asynchronous per-frame metadata extraction** via FFmpeg's [`showinfo`](https://ffmpeg.org/ffmpeg-filters.html#showinfo) filter. When enabled, the [`generateFrame()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.generateFrame) generator yields `(frame, metadata)` tuples instead of plain ndarrays, where `metadata` is a dict with the following keys:

    - **`frame_num`** _(int)_: monotonic frame index as emitted by FFmpeg.
    - **`pts_time`** _(float)_: presentation timestamp in seconds — the exact millisecond the frame is meant to appear, crucial for VFR (Variable-Frame-Rate) sources.
    - **`is_keyframe`** _(bool)_: `True` if the frame is a keyframe (I-frame).
    - **`frame_type`** _(str)_: one of `"I"` _(keyframe)_, `"P"` _(predictive)_, `"B"` _(bi-predictive)_, or `"?"` _(unknown)_.

    A background daemon thread parses `showinfo` lines off FFmpeg's stderr and feeds them into a thread-safe queue, so the main `stdout` frame pipe is never throttled. It can be used as follows:

    !!! warning "This flag is **incompatible with `-filter_complex`** (graph-label routing is ambiguous). If both are supplied, a warning is logged and `-extract_metadata` is disabled for that pipeline. A pre-existing `-vf` filter **is preserved** — `showinfo` is comma-chained onto it automatically."

    !!! warning "Frames are **never duplicated or dropped** to keep a constant framerate when this flag is enabled _(via `-fps_mode passthrough`, or `-vsync passthrough` before FFmpeg 5.1)_, so a VFR source yields exactly its own frames, each with its own metadata. Defining `-r`, `-fpsmax`, `-fps_mode` or `-vsync` yourself overrides this and can pair frames with wrong metadata. To change framerate, use `-vf fps=<rate>` instead."

    !!! info "When seeking with the output option `-ss`, `pts_time` keeps the original position in the source _(e.g. starts at `1.0` with `"-ss": "1"`)_. With the faster input seeking _(`"-ffprefixes": ["-ss", "1"]`)_, it counts from the seek point instead."

    !!! tip "Enables **Smart Keyframe Extraction**: for workflows like perceptual hashing, scene-change detection, or heavy AI-model inference (YOLO, ResNet, etc.) that only need I-frames, you can skip P/B frames entirely and reduce downstream compute by 10–50×, depending on the source's GOP size."

    ```python
    # define suitable parameter
    ffparams = {"-extract_metadata": True} # yields (frame, meta) tuples
    ```

    Example: skip every non-keyframe for heavy AI inference.

    ```python
    decoder = FFdecoder("input.mp4", **{"-extract_metadata": True}).formulate()

    for frame, meta in decoder.generateFrame():
        if not meta["is_keyframe"]:
            continue
        results = heavy_ai_model.predict(frame)  # runs on ~1-2 frames per second
    ```

&ensp;

* **`-stabilize`** _(bool/dict)_: This attribute can be enabled(`True`) to **stabilize shaky video** via FFmpeg's two-pass [`vidstabdetect`](https://ffmpeg.org/ffmpeg-filters.html#vidstabdetect) and [`vidstabtransform`](https://ffmpeg.org/ffmpeg-filters.html#vidstabtransform) filters. [`formulate()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.formulate) runs the first pass over the whole source, then frames are decoded with the second one. Its default value is `False`. It can be used as follows:

    ```python
    # define suitable parameter
    ffparams = {"-stabilize": True} # stabilizes video with default options
    ```

    It also accepts a dictionary of options of both filters:

    ```python
    # define suitable parameter
    ffparams = {"-stabilize": {"shakiness": 8, "smoothing": 30}} # stabilizes video with given options
    ```

    !!! warning "If stabilization isn't possible, a warning is logged and the **original frames** are decoded. This happens with FFmpeg compiled without `--enable-libvidstab`, live or endless sources and sources without a duration _(as they must be read twice)_, multiple inputs, `-filter_complex`, and invalid options."

    !!! warning "`formulate()` **blocks** until the first pass ends, which can take minutes for long videos, and `terminate()` can't stop it, but only prevents decoding after it. Use `-frames:v` to shorten it."

    !!! info "The `optalgo` option defaults to `gauss` here, as FFmpeg's own default `opt` zooms even steady video in by about 15% with vid.stab 1.3 and newer. Use `{"optalgo": "opt"}` to switch."

    !!! info "User-defined `-vf` filters run **before** stabilization, and `-extra_outputs` are **not** stabilized."

    !!! example "Video stabilization usage recipes :material-pot-steam: can found [here ➶](../../recipes/advanced/stabilize-video/#stabilizing-video)"

&ensp;

* **`-capture_stderr`** _(bool)_: This attribute can be enabled(`True`) to capture the last 50 lines of FFmpeg's stderr output for diagnosing pipeline failures. When enabled, captured lines are available via the [`stderr_tail`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.stderr_tail) property, and if FFmpeg exits with a non-zero code mid-stream, they are logged at error level as the [`generateFrame()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.generateFrame) generator ends. Its default value is `False`. It can be used as follows:

    !!! info "With `verbose=True`, captured stderr is still echoed to the console, so log output stays unchanged."

    !!! tip "FFmpeg exit code is returned by [`terminate()`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.terminate) and also available via the [`returncode`](../../reference/ffdecoder/#deffcode.ffdecoder.FFdecoder.returncode) property, regardless of this flag."

    ```python
    # define suitable parameter
    ffparams = {"-capture_stderr": True} # captures FFmpeg stderr tail

    decoder = FFdecoder("input.mp4", **ffparams).formulate()
    for frame in decoder.generateFrame():
        ...
    if decoder.terminate():  # non-zero exit code
        print("\n".join(decoder.stderr_tail))
    ```

&ensp;

* **`-disable_ffmpeg_window`** _(bool)_: This attribute can be used to prevent the FFmpeg command line window from appearing when using the FFdecoder API on Windows. This is especially useful when creating an `.exe` file for your Python script with logging disabled(`verbose=False`), as it stops the FFmpeg window from popping up even in windowed or no-console mode. Its usage is as follows:

    !!! warning "The `-disable_ffmpeg_window` flag is only available on :fontawesome-brands-windows: Windows OS with logging disabled."

    ```python
    # define suitable parameter
    ffparams = {"-disable_ffmpeg_window": True} # disables FFmpeg creation window
    ```

&ensp;

* **`-passthrough_audio`** _(bool/list)_ : _(Yet to be supported)_

&nbsp; 

[^1]: **Default pixel-format** is calculated variably in FFdecoder API:
      
      - [x] If `frame_format != "null"`: 
        - If `frame_format` parameter is valid and supported: Default pixel-format is `frame_format` parameter value.
        - If `frame_format` parameter is **NOT** valid or supported:
            - If `output_frame_pixfmt` metadata is available: Default pixel-format is `output_frame_pixfmt` metadata value.
            - If `output_frame_pixfmt` metadata is **NOT** available: Default pixel-format is `rgb24` if supported otherwise `source_video_pixfmt` metadata value.
      - [x] If `frame_format == "null"`: Default pixel-format is `source_video_pixfmt` metadata value


<!--
External URLs
-->
[gitter]: https://gitter.im/deffcode-python/community