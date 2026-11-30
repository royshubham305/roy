Roy on Windows: bundled TinyCC (Windows) and import libraries
=============================================================
tcc.exe, libtcc.dll, include/, lib/, libtcc/ come from
tcc-0.9.27-win64-bin.zip (GNU Savannah, 17 Dec 2017, LGPL),
489,586 bytes, SHA-256
34a721949a2583fdff725312da092fa0f5f1f284b702e6f811c6954714faabb2.
The 32-bit i386-win32-tcc.exe, doc/ and examples/ were not bundled:
Roy on Windows is 64-bit only for v1.

Import definition files (.def) in lib/:
- gdi32.def, user32.def: as shipped in the zip, untouched.
- kernel32.def, msvcrt.def: the shipped lists PLUS the exports the
  shipped lists were missing, merged in (see stage10-notes-phaseB2.md).
  The shipped kernel32.def had no SRWLOCK / condition-variable /
  GetSystemTimePreciseAsFileTime entries at all, so no Roy program
  could link under tcc.exe without them.
- ws2_32.def, bcrypt.def: new files, not in the zip at all. The zip
  ships no Winsock or BCrypt import library, so -lws2_32 / -lbcrypt
  could not link.
The added exports were generated with the bundled tcc.exe itself:
  tcc.exe -impdef <dll> -o <dll>.def
run under Wine 9.0 against Wine's system32 DLLs, then merged with the
shipped lists (union, sorted, duplicates removed). A .def file is only
a list of export names; the real proof is a link on real Windows, and
Phase C must re-check these lists against real Windows DLLs.
On a real Windows machine the same command against the real DLLs
regenerates them.
