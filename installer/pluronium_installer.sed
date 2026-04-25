[Version]
Class=IEXPRESS
SEDVersion=3

[Options]
PackagePurpose=InstallApp
ShowInstallProgramWindow=1
HideExtractAnimation=0
UseLongFileName=1
InsideCompressed=0
CAB_FixedSize=0
CAB_ResvCodeSigning=0
RebootMode=N
InstallPrompt=
DisplayLicense=
FinishMessage=Pluronium Sound Boarder has been installed.
TargetName=installer\PluroniumSoundBoarderInstaller.exe
FriendlyName=Pluronium Sound Boarder Installer
AppLaunched=install.bat
PostInstallCmd=<None>
AdminQuietInstCmd=install.bat
UserQuietInstCmd=install.bat
SourceFiles=SourceFiles

[SourceFiles]
SourceFiles0=installer\

[SourceFiles0]
%FILE0%=
%FILE1%=

[Strings]
FILE0="install.bat"
FILE1="pluronium_payload.zip"
