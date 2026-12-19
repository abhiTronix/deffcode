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

# FFmpeg Installation Doc

<figure>
  <a href="http://ffmpeg.org/"><img src="../assets/images/ffmpeg.png" loading="lazy" alt="FFmpeg"/></a>
</figure>

&thinsp;

==:warning: **DeFFcode APIs requires FFmpeg binaries to be installed for all of its core functionality.**==


You can following machine-specific instructions for its configuration/installation:

!!! fail "DeFFcode APIs will throw **RuntimeError**, if they failed to detect valid FFmpeg executables on your system."
!!! tip "Enable verbose ([`verbose=True`](../reference/ffdecoder/params/#verbose)) for debugging FFmpeg validation process."
!!! tip "Video stabilization needs FFmpeg compiled with optional vid.stab library. See [how to check for it, or compile it yourself ➶](../recipes/advanced/stabilize-video/#checking-ffmpeg-for-vidstab-support)"

&thinsp;

## :material-linux: Linux FFmpeg Installation

DeFFcode APIs supports **Auto-Detection** and **Manual Configuration** methods on a Linux OS machines:

### A. Auto-Detection 

!!! quote "This is a recommended approach on Linux Machines"

If DeFFcode APIs do not receive any input from the user on [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter, then they try to **auto-detect** the required FFmpeg installed binaries through a validation test that employs `subprocess` python module on the Linux OS systems.

!!! abstract "You can install easily install official FFmpeg according to your Linux Distro by following [this post ➶](https://www.tecmint.com/install-ffmpeg-in-linux/)"


### B. Manual Configuration

* **Download:** You can also manually download the latest Linux Static Binaries _(based on your machine architecture)_ from the link below:
    
    <div style="
            padding: 10px; 
            border: 2px solid lightgray;
            border-radius: 2px 10px;
            margin: 10px;">
    **:material-file-download: Linux Static Binaries:** http://johnvansickle.com/ffmpeg/
    </div>

* **Assignment:** Then, you can easily assign the custom path to the folder containing FFmpeg executables(`for e.g 'ffmpeg/bin'`)  or path of `ffmpeg` executable itself to the [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter in the DeFFcode APIs.

    !!! warning "If binaries were not found at the manually specified path, DeFFcode APIs will throw **RuntimeError**!"

&nbsp;

&nbsp;

## :fontawesome-brands-windows: Windows FFmpeg Installation

!!! danger "Breaking change in DeFFcode `v0.3.1`: FFmpeg is no longer auto-downloaded on Windows"

    DeFFcode APIs no longer download FFmpeg Static Binaries on Windows machines. They now use FFmpeg from the system `PATH`, or the binaries assigned through the [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter, just like on Linux and MacOS machines. If neither is valid, then DeFFcode APIs will throw **RuntimeError**!

    * Binaries auto-downloaded by older versions _(e.g. `C:\Temp\ffmpeg-static-win64-gpl\bin`)_ are no longer used automatically. Assign that folder to the `custom_ffmpeg` parameter, or install FFmpeg as explained below.
    * The `-ffmpeg_download_path` parameter is deprecated, and ignored with a warning.

DeFFcode APIs supports **Auto-Detection** and **Manual Configuration** methods on Windows OS machines:

### A. Auto-Detection

!!! quote "This is a recommended approach on Windows Machines"

If DeFFcode APIs do not receive any input from the user on [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter, then they try to **auto-detect** the required FFmpeg installed binaries on the system `PATH` through a validation test that employs `subprocess` python module on the Windows OS systems.

You can easily install FFmpeg on the system `PATH` of your Windows machine with any of these package managers:

* **[WinGet](https://winstall.app/apps/Gyan.FFmpeg):**

    ```sh
    winget install Gyan.FFmpeg
    ```

* **[Chocolatey](https://community.chocolatey.org/packages/ffmpeg):**

    ```sh
    choco install ffmpeg
    ```

* **[Scoop](https://bjansen.github.io/scoop-apps/main/ffmpeg-shared/):**

    ```sh
    scoop install main/ffmpeg-shared
    ```

!!! tip "Open a new terminal after installing, so that the updated system `PATH` is picked up."


### B. Manual Configuration

* **Download:** You can also manually download the latest Windows Static Binaries _(based on your machine arch(x86/x64))_ from the link below:
    
    <div style="
            padding: 10px; 
            border: 2px solid lightgray;
            border-radius: 2px 10px;
            margin: 10px;">
      **:material-file-download: Windows Static Binaries:** https://ffmpeg.org/download.html#build-windows
    </div>

*  **Assignment:** Then, you can easily assign the custom path to the folder containing FFmpeg executables(`for e.g 'C:/foo/Downloads/ffmpeg/bin'`) or path of `ffmpeg.exe` executable itself to the [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter in the DeFFcode APIs.

    !!! warning "If binaries were not found at the manually specified path, DeFFcode APIs will throw **RuntimeError**!"


&nbsp;

&nbsp;

## :material-apple: MacOS FFmpeg Installation

DeFFcode APIs supports **Auto-Detection** and **Manual Configuration** methods on MacOS OS machines:

### A. Auto-Detection

!!! quote "This is a recommended approach on MacOS Machines"

If DeFFcode APIs do not receive any input from the user on [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter, then they try to **auto-detect** the required FFmpeg installed binaries through a validation test that employs `subprocess` python module on the MacOS systems.

!!! abstract "You can easily install FFmpeg on your MacOS machine by following [this tutorial ➶](https://trac.ffmpeg.org/wiki/CompilationGuide/macOS)"

### B. Manual Configuration

* **Download:** You can also manually download the latest MacOS Static Binaries _(only x64 Binaries)_ from the link below:
    
    <div style="
            padding: 10px; 
            border: 2px solid lightgray;
            border-radius: 2px 10px;
            margin: 10px;">
    **:material-file-download: MacOS Static Binaries:** https://ffmpeg.org/download.html#build-mac
    </div>

* **Assignment:** Then, you can easily assign the custom path to the folder containing FFmpeg executables(`for e.g 'ffmpeg/bin'`) or path of `ffmpeg` executable itself to the [**`custom_ffmpeg`**](../reference/ffdecoder/params/#custom_ffmpeg) parameter in the DeFFcode APIs.


    !!! warning "If binaries were not found at the manually specified path, DeFFcode APIs will throw **RuntimeError**!"

   
&nbsp;

