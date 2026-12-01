py_edl_editor
=============

[![PyPI version](https://badge.fury.io/py/py_edl_editor.svg)](https://badge.fury.io/py/py_edl_editor)
![workflow](https://github.com/ThomasWeckenmann/py_edl_editor/actions/workflows/build.yml/badge.svg)
[![codecov](https://codecov.io/gh/ThomasWeckenmann/py_edl_editor/branch/main/graph/badge.svg?token=L68DDHRZAS)](https://codecov.io/gh/ThomasWeckenmann/py_edl_editor)
[![Maintainability](https://api.codeclimate.com/v1/badges/dbfe6a28130fd9e06566/maintainability)](https://codeclimate.com/github/ThomasWeckenmann/py_edl_editor/maintainability)

A python EDL (Edit Decision List) GUI. EDL parsing is based on the EDL
library by Simon Hargreaves https://pypi.org/project/edl/ and uses
[timecode](https://pypi.org/project/timecode/).
Also using the cdl_convert library by Sean Wallitsch:
https://github.com/shidarin/cdl_convert

Work in progress, so collaboration welcome.

![py_edl_editor](https://raw.githubusercontent.com/ThomasWeckenmann/py_edl_editor/main/py_edl_editor_gui.png)

Installation:

    pip install py_edl_editor

Usage without EDL:

    edl_editor

Usage with EDL:

    edl_editor [path_to_edl] [optional framerate]
    edl_editor path_to_edl.edl 24

Accepted framerate values ['60', '59.94', '50', '30', '29.97', '25', '24',
'23.98'].

Works with Python 3.11, 3.12, 3.13 and 3.14. PySide6 6.12 needs macOS 14
or newer, or Linux with glibc 2.34 or newer (2.39 on ARM64).

Dependencies:

    PySide6-Essentials
    cdl_convert
    timecode

EDL reading and writing is based on the edl library by Simon Hargreaves (MIT,
see LICENSE-edl). "Show OTIO Timeline" needs the OpenTimelineIO viewer
(otioview) and its EDL adapter, which are installed separately.

(The MIT License)

Copyright © 2021-2026 Thomas Weckenmann <tweckenmann0711@gmail.com>

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the ‘Software’), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED ‘AS IS’, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
