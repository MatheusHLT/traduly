[Setup]
AppName=Traduly
AppVersion=1.2.0
DefaultDirName={autopf}\Traduly
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=saida
OutputBaseFilename=Instalar-Traduly
SetupIconFile=traduly.ico
UninstallDisplayIcon={app}\Traduly.exe
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; Flags: unchecked

[Files]
Source: "dist\Traduly\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Traduly"; Filename: "{app}\Traduly.exe"
Name: "{autodesktop}\Traduly"; Filename: "{app}\Traduly.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Traduly.exe"; Description: "Abrir o Traduly"; Flags: nowait postinstall skipifsilent
