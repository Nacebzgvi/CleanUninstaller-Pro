[Setup]
AppName=CleanUninstaller Pro
AppVersion=1.0
AppPublisher=topal
AppPublisherURL=https://github.com/Nacebzgvi
DefaultDirName={pf}\CleanUninstaller Pro
DefaultGroupName=CleanUninstaller Pro
OutputBaseFilename=CleanUninstallerSetup
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\clean_uninstaller.exe

[Files]
Source: "dist\clean_uninstaller.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\CleanUninstaller Pro"; Filename: "{app}\clean_uninstaller.exe"
Name: "{commondesktop}\CleanUninstaller Pro"; Filename: "{app}\clean_uninstaller.exe"
