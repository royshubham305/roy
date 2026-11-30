; Roy 0.38 installer for Windows, built with Inno Setup 6.
;
; How it is built. The GitHub Actions workflow runs on a real Windows
; machine, runs PyInstaller from roy.spec in this same folder, then
; runs ISCC.exe on this script. PyInstaller writes dist\roy.exe, and
; Inno Setup reads every path in this script relative to this script's
; own folder, which is the repo root, so dist\roy.exe means the file
; the workflow just built. Nothing here is compiled on this machine.
;
; What it installs. roy.exe, the Windows TinyCC compiler, the Roy
; standard library, the lldb pretty printer, a hello.roy sample, and
; the license. It can add the install folder to PATH, and it makes
; double clicking a .roy file run it with roy.exe. Uninstall removes
; only what this installer put there, never the user's own files.
;
; What it does not do. The installer is unsigned for v1, so Windows
; SmartScreen will say Windows protected your PC, and the user clicks
; More info, then Run anyway. The release notes explain those clicks.
; There is no icon file in the repo yet, so the installer uses the
; plain Inno Setup look until one is added.

#define MyAppName "Roy"
#define MyAppVersion "0.38"
#define MyAppPublisher "Shubham Yadav"
#define MyAppURL "https://github.com/royshubham305/roy"

[Setup]
AppId={{4848174c-6a32-467c-a4a8-b738ab3ab3f0}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
VersionInfoVersion=0.38.0.0
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
AppCopyright=Copyright (c) 2026 Shubham Yadav
DefaultDirName={pf}\Roy
DefaultGroupName=Roy
LicenseFile=LICENSE
; Roy on Windows is 64 bit only for v1, so refuse a 32 bit machine
; and install into the real Program Files folder.
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64
; Program Files and the machine wide PATH both need admin rights.
PrivilegesRequired=admin
; Tell Windows the environment changed, so a new terminal picks up
; the PATH entry without a restart.
ChangesEnvironment=yes
OutputBaseFilename=roy-0.38-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; No SetupIconFile yet: there is no .ico file in the repo to point at.
; When one is added, point SetupIconFile at it here.

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
; PATH is on by default. The user can untick it, and can still run Roy
; with the full path or from the Start menu sample. There is no
; "checked" flag in Inno Setup: a task is checked by default, so no
; flag is needed here. Run #5 failed on exactly that, ISCC said the
; Flags parameter includes an unknown flag.
Name: "addtopath"; Description: "Add Roy to PATH, so roy works in a new terminal"; GroupDescription: "Setup options:"

[InstallDelete]
; An earlier bad bundle could have shipped the Linux TinyCC in bin.
; Remove those Linux files before the Windows ones go in. The Windows
; compiler lives in bin\win64, so this never touches a Windows file.
; Only these two Linux leftovers are removed, nothing else.
Type: files; Name: "{app}\bin\tcc"
Type: filesandordirs; Name: "{app}\bin\lib"

[Files]
; The program itself, built by PyInstaller from roy.spec just before
; this script runs. One file, console program, needs nothing else.
Source: "dist\roy.exe"; DestDir: "{app}"; Flags: ignoreversion
; The Windows TinyCC compiler, so Roy programs compile with nothing
; else to install. The exe already carries its own copy of bin inside
; itself and finds it at run time, so this folder is installed so the
; compiler is visible and replaceable, not because the exe needs it.
; That is the honest reason it is here, and it stays true until the
; driver is changed to use this folder instead of its built in copy.
Source: "bin\win64\tcc.exe"; DestDir: "{app}\bin\win64"; Flags: ignoreversion
Source: "bin\win64\libtcc.dll"; DestDir: "{app}\bin\win64"; Flags: ignoreversion
Source: "bin\win64\README-ROY.txt"; DestDir: "{app}\bin\win64"; Flags: ignoreversion
Source: "bin\win64\include\*"; DestDir: "{app}\bin\win64\include"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "bin\win64\lib\*"; DestDir: "{app}\bin\win64\lib"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "bin\win64\libtcc\*"; DestDir: "{app}\bin\win64\libtcc"; Flags: ignoreversion recursesubdirs createallsubdirs
; The Roy standard library, the .roy files a program imports.
Source: "lib\*"; DestDir: "{app}\lib"; Flags: ignoreversion recursesubdirs createallsubdirs
; Pretty printer for lldb, next to roy.exe. It only helps users who
; have lldb installed, so it is installed quietly, not advertised.
Source: "lldb_roy.py"; DestDir: "{app}"; Flags: ignoreversion
; A first program to run, so the user has something to try at once.
Source: "examples\hello.roy"; DestDir: "{app}\examples"; Flags: ignoreversion
; The license, so it is on the machine with the program.
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; A Start menu entry that runs the hello sample in a window that stays
; open, so the user sees the result. The command window is opened by
; cmd with /k, so it does not close when the program ends.
Name: "{group}\Roy hello.roy"; Filename: "{cmd}"; Parameters: "/k ""{app}\roy.exe"" run ""{app}\examples\hello.roy"""; WorkingDir: "{app}\examples"
Name: "{group}\Uninstall Roy"; Filename: "{uninstallexe}"

[Registry]
; PATH entry. This is the standard Inno Setup pattern: {olddata} holds
; the PATH as it was before install, and Inno Setup puts that value
; back on uninstall, so the entry is added on install and removed on
; uninstall, with no leftover and no duplicate on reinstall.
; Only written when the user keeps the PATH task ticked.
Root: HKLM; Subkey: "SYSTEM\CurrentControlSet\Control\Session Manager\Environment"; ValueType: expandsz; ValueName: "Path"; ValueData: "{app};{olddata}"; Flags: preservestringtype; Tasks: addtopath; Check: NeedsAddPath(ExpandConstant('{app}'))
; File association. Double clicking a .roy file runs it with roy.exe.
; The command runs through cmd with /k, so the window stays open
; after the program ends and the user can read the result. Without
; /k the window closed as soon as the program ended, and the output
; was gone before it could be read.
; The keys are the ones this installer creates, and uninstall removes
; them. Every one of these needs uninsdeletekey, the whole key, not
; uninsdeletevalue, which only deletes the value and leaves an empty
; key behind. Run #10 failed on exactly that: the .roy key was still
; there after uninstall, empty, because its flag was uninsdeletevalue.
; The user's own .roy files are never touched, only these keys.
Root: HKCR; Subkey: ".roy"; ValueType: string; ValueName: ""; ValueData: "RoyFile"; Flags: uninsdeletekey
Root: HKCR; Subkey: "RoyFile"; ValueType: string; ValueName: ""; ValueData: "Roy program"; Flags: uninsdeletekey
Root: HKCR; Subkey: "RoyFile\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\roy.exe,0"; Flags: uninsdeletekey
Root: HKCR; Subkey: "RoyFile\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{cmd}"" /k ""{app}\roy.exe"" run ""%1"""; Flags: uninsdeletekey

[Run]
; Offer to run the hello sample when install finishes. It runs in a
; command window that stays open, so the user sees the result.
Filename: "{cmd}"; Parameters: "/k ""{app}\roy.exe"" run ""{app}\examples\hello.roy"""; Description: "Run the hello.roy sample"; Flags: postinstall skipifsilent

[Code]
{* True when the install folder is not already on PATH, so a reinstall
   never adds the same folder twice. Case does not matter on Windows,
   so both sides are compared in upper case, with a ; on each end so
   a short folder name never matches part of a longer one. *}
function NeedsAddPath(Param: string): boolean;
var
  OrigPath: string;
begin
  if not RegQueryStringValue(HKEY_LOCAL_MACHINE,
    'SYSTEM\CurrentControlSet\Control\Session Manager\Environment',
    'Path', OrigPath)
  then begin
    Result := True;
    exit;
  end;
  Result := Pos(';' + UpperCase(Param) + ';', ';' + UpperCase(OrigPath) + ';') = 0;
end;

{* On uninstall, take the install folder back out of the machine PATH.
   The Registry entry already saves the old PATH and restores it,
   but run #8 showed the folder can still be there after
   a silent uninstall, so this removes it directly as well. It only
   touches the one folder, and only when it is there. The PATH is an
   expanding string on Windows, so it is written back that way. *}
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Path, AppDir: string;
begin
  if CurUninstallStep = usUninstall then begin
    AppDir := ExpandConstant('{app}');
    if RegQueryStringValue(HKEY_LOCAL_MACHINE,
      'SYSTEM\CurrentControlSet\Control\Session Manager\Environment',
      'Path', Path) then begin
      if Pos(';' + UpperCase(AppDir) + ';', ';' + UpperCase(Path) + ';') > 0 then begin
        StringChangeEx(Path, AppDir + ';', '', False);
        StringChangeEx(Path, ';' + AppDir, '', False);
        RegWriteExpandStringValue(HKEY_LOCAL_MACHINE,
          'SYSTEM\CurrentControlSet\Control\Session Manager\Environment',
          'Path', Path);
      end;
    end;
  end;
end;
