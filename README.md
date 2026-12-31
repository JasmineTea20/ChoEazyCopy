[![github](https://img.shields.io/github/stars/Cinchoo/ChoEazyCopy.svg)]()

# ChoEazyCopy（简体中文汉化版）

本仓库是 [Cinchoo/ChoEazyCopy](https://github.com/Cinchoo/ChoEazyCopy) 的 fork，为界面增加了简体中文，并保留英文切换：

- 界面文字（按钮、标签、提示、属性网格选项名/分组/参数说明、消息框、状态栏、日志与托盘菜单）全部走 `Properties/Strings.resx`（英文）与 `Properties/Strings.zh-CN.resx`（中文）资源文件，共 351 条；
- 启动默认显示中文，可在左上角齿轮菜单 →「语言」里切换回 English（保存设置后自动重启生效）；
- 属性网格的 `[Description]` / `[Category]` / `[DisplayName]` 改用 `LocalizedDescriptionAttribute` 等子类按资源键取值；
- 工程改为 SDK 风格 csproj（`net48` + `UseWPF`），装好 .NET SDK 后直接 `dotnet build ChoEazyCopy.csproj -c Release` 即可编译，不再需要 Visual Studio。

汉化工具链在 `tools/`，译文数据在 `Localization/strings.json`：改完译文跑 `python tools/gen_resx.py` 重新生成 resx 与 `Strings.Designer.cs` 即可。上游更新时用 `tools/localize_scan.py` 找出新增的英文串、补齐 `zh` 后再生成。

未汉化的部分：RoboCopy 自身的输出（外部程序）、属性网格里枚举下拉的成员名、以及注册表右键扩展名 `Open with ChoEazyCopy...`（属性常量无法取资源）。

---

# ChoEazyCopy, a RoboCopy GUI
Simple and powerful GUI to the Microsoft RoboCopy tool
RoboCopy is a powerful tool included in Microsoft Windows Server that is used to perform more advanced file replication tasks. The biggest benefit you'll find is the ability to create full mirror duplicates of two file structures (including all subdirectories and files, if you choose). RoboCopy also allows you to preserve all of the associated file information, including date and time stamps, security access control lists (ACLs) and more, which is missing from normal file copy operations.

For people who like to work with the command line, RoboCopy.exe, as it is, is great enough for them. However for those who are comfortable to work with a GUI, here is EazyCopy, a simple and intuitive GUI tool for the RoboCopy command.

This tool is developed using Cinchoo - An application framework for .NET. It is another working example of using some of the key features of the Cinchoo framework.

Features:

* Simple and intuitive GUI.
* Compose and Save the options as a profile for reuse.
* Run multiple instances.
* Run and launch from Windows System Tray
* Provides a text box with RoboCopy commands associated with the changes to the properties.
* Display immediate hints for an option highlighted in the property grid or in the text editor.
* The ability to run the RoboCopy within the GUI.

![alt text](Images/EazyCopyMain.PNG)
![alt text](Images/EazyCopyMain1.PNG)
 
#### To read more about this tool, please refer to the CodeProject article below

[Cinchoo - EazyCopy, yet another RoboCopy GUI](http://www.codeproject.com/Articles/988605/Cinchoo-EazyCopy-yet-another-RoboCopy-GU)

## Binaries can be downloaded from 

[Download Binaries](https://github.com/Cinchoo/ChoEazyCopy/releases)

### This software requires .NET Framework 4 / .NET Framework 4.5.2 / .NET Framework 4.8

[.NET Framework 4](https://www.microsoft.com/en-us/download/confirmation.aspx?id=17718)

[.NET Framework 4.5.2](https://www.microsoft.com/en-us/download/details.aspx?id=42642)

[.NET Framework 4.8](https://dotnet.microsoft.com/en-us/download/dotnet-framework/net48)

## Setup
* Download latest binary zip file from https://github.com/Cinchoo/ChoEazyCopy/releases
* Unzip to local drive (ex c:\ChoEazyCopy)
* Run ChoEazyCopy.exe from the unzip folder.
* This tool requires RoboCopy.exe (which is part of OS), must be in system path. If not, it can be specified in tool.
<img width="950" height="600" alt="image" src="https://github.com/user-attachments/assets/a91edcea-7f44-43b0-aa0a-8d4e8326be9c" />

## Help
You can read this article for more information about this tool

https://cinchoo.medium.com/eazycopy-yet-another-robocopy-gui-96b2713bf324
  
## Donate
If this project helps you be more productive, you can buy me a cup of coffee :)

[$10](https://buy.stripe.com/8wM7u54Gk2SQ4us001)/[$25](https://buy.stripe.com/8wMdSt5KogJGf969AE)/[$50](https://buy.stripe.com/28o5lX4Gk652e527su)/[$100](https://buy.stripe.com/eVa3dP2ycbpm0ec6or)

