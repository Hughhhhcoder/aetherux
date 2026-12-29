#!/usr/bin/env python3
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Filtering runtime log events in the aether logs CLI."""

import contextlib
import io
import os
import runpy
import sys
import unittest
from unittest import mock

_LOGS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "aether_logs.py")


class FollowLogsTest(unittest.TestCase):

  def _follow(self, *args):
    stream = io.BytesIO(
        b'data: {"reload_epoch":0,"message":"first load"}\n\n'
        b'data: {"reload_epoch":1,"message":"after edit"}\n\n'
    )
    output = io.StringIO()
    with mock.patch("urllib.request.urlopen", return_value=stream):
      with mock.patch.object(sys, "argv", [_LOGS, "--follow", *args]):
        with contextlib.redirect_stdout(output):
          runpy.run_path(_LOGS, run_name="__main__")
    return output.getvalue()

  def test_follow_filters_by_reload_epoch(self):
    output = self._follow("--epoch", "1")
    self.assertNotIn("first load", output)
    self.assertIn("after edit", output)

  def test_epoch_zero_is_a_filter(self):
    output = self._follow("--epoch", "0")
    self.assertIn("first load", output)
    self.assertNotIn("after edit", output)

  def test_follow_without_epoch_includes_both(self):
    output = self._follow()
    self.assertIn("first load", output)
    self.assertIn("after edit", output)


if __name__ == "__main__":
  unittest.main()
