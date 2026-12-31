#!/usr/bin/env python3
"""Localize code-behind string literals (MessageBox text, status messages, tray menu).

    python tools/localize_code.py && python tools/gen_resx.py

* adds the new keys (English + Chinese) to localization/strings.json
* replaces the exact literals in the .cs files with Strings.Key / Loc.F("Key", args)
* every replacement asserts its expected occurrence count, so a re-run on an
  already-patched tree fails loudly instead of corrupting anything
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRINGS = os.path.join(ROOT, "localization", "strings.json")

NEW_KEYS = {
    # MainWindow.xaml.cs
    "Ui_Ready": ("Ready", "就绪"),
    "Msg_FileDoesNotExist": ("File `{0}` does not exists.", "文件 `{0}` 不存在。"),
    "Tooltip_SourceDirectory": ("Source directory.", "源目录。"),
    "Tooltip_BackupTasksDirectory": ("Backup Tasks directory.", "备份任务目录。"),
    "Tooltip_DirectoryNotExists": ("Direcory not exists.", "目录不存在。"),
    "Tooltip_GridHiddenWhileRunning": ("Grid will be hidden while task running.", "任务运行时将隐藏此区域。"),
    "Dlg_ChooseSourceFolder": ("Choose source folder...", "选择源文件夹..."),
    "Dlg_ChooseDestFolder": ("Choose copy/move folder to...", "选择目标文件夹..."),
    "Dlg_ChooseBackupTasksFolder": ("Choose Backup Tasks folder...", "选择备份任务文件夹..."),
    "Msg_AnalyzingRoboCopy": ("Analyzing RoboCopy operation...", "正在分析 RoboCopy 操作..."),
    "Status_CopiedProgress": ("Copied {0:N0} of {1:N0} files; Copied {2} of {3}", "已复制 {0:N0} / {1:N0} 个文件；已复制 {2} / {3}"),
    "Status_MovedProgress": ("Moved {0:N0} of {1:N0} files; Moved {2} of {3}", "已移动 {0:N0} / {1:N0} 个文件；已移动 {2} / {3}"),
    "Msg_ConfirmRemoveOriginalFiles": ("Are you sure you wish to remove original file(s)? This CANNOT be undone!", "确定要删除原始文件吗？此操作无法撤销！"),
    "Msg_ConfirmRemoveOriginalFilesFolders": ("Are you sure you wish to remove original file(s) / folder(s)? This CANNOT be undone!", "确定要删除原始文件和文件夹吗？此操作无法撤销！"),
    "Msg_ConfirmStopOperation": ("Are you sure you want to stop the operation?", "确定要停止当前操作吗？"),
    "Msg_SaveUntitled": ("Do you want to save settings changes to untitled?", "是否保存对未命名任务的更改？"),
    "Msg_SaveTo": ("Do you want to save settings changes to '{0}'?", "是否将更改保存到“{0}”？"),
    "Dlg_FilterEazyCopyFiles": ("EazyCopy files|*{0}", "EazyCopy 任务文件|*{0}"),
    "Msg_FailedSaving": ("Failed saving settings to file. {0}", "保存设置文件失败。{0}"),
    "Msg_FailedLoadingTask": ("Failed to load `{0}` task. {1}", "加载任务 `{0}` 失败。{1}"),
    "Msg_CloseWhileRunning": ("File operation is in progress. Are you sure want to close the application?", "文件操作正在进行中，确定要关闭程序吗？"),
    "Msg_ConfirmClose": ("Are you sure want to close the application?", "确定要关闭程序吗？"),
    "Msg_TaskQueued": ("`{0}` task queued successfully.", "任务 `{0}` 已加入队列。"),
    "Msg_TaskQueueFailed": ("`{0}` task failed to queue.", "任务 `{0}` 加入队列失败。"),
    "Msg_ConfirmDeleteTask": ("Are you sure you want to delete `{0}` task?", "确定要删除任务 `{0}` 吗？"),
    "Msg_FailedDeleteTask": ("Failed to delete `{0}` task. {1}", "删除任务 `{0}` 失败。{1}"),
    "Msg_FailedCloneTask": ("Failed to clone `{0}` task. {1}", "克隆任务 `{0}` 失败。{1}"),
    "Msg_ConfirmRemoveTask": ("Are you sure you want to remove `{0}` task?", "确定要移除任务 `{0}` 吗？"),
    "Msg_FailedRemoveTask": ("Failed to remove `{0}` task. {1}", "移除任务 `{0}` 失败。{1}"),
    "Msg_OperationTerminatedByShutdown": ("Operation terminated by application shutdown.", "操作因程序关闭而终止。"),
    # ChoRoboCopyManager.cs
    "Log_StartingRoboCopy": ("Starting RoboCopy operation...", "开始 RoboCopy 操作..."),
    "Log_StartingRoboCopyOps": ("Starting RoboCopy operations...", "开始 RoboCopy 操作..."),
    "Log_ExecutingPreCommands": ("Executing pre-process commands...", "正在执行前置命令..."),
    "Log_SkipPreCommands": ("SKIP: Executing pre-process commands...", "跳过：执行前置命令..."),
    "Log_ExecutingPostCommands": ("Executing post-process commands...", "正在执行后置命令..."),
    "Log_SkipPostCommands": ("SKIP: Executing post-process commands...", "跳过：执行后置命令..."),
    "Log_OpsFailed": ("RoboCopy operations failed.", "RoboCopy 操作失败。"),
    "Log_OpsCompleted": ("RoboCopy operations completed successfully.", "RoboCopy 操作已成功完成。"),
    "Log_OpCompleted": ("RoboCopy operation completed successfully.", "RoboCopy 操作已成功完成。"),
    "Log_OpsCancelled": ("RoboCopy operations cancelled by user.", "RoboCopy 操作已被用户取消。"),
    "Log_OpCancelled": ("RoboCopy operation canceled by user.", "RoboCopy 操作已被用户取消。"),
    "Log_OpFailed": ("RoboCopy operation failed.", "RoboCopy 操作失败。"),
    "Log_PerformingRoboCopy": ("Performing RoboCopy operation...", "正在执行 RoboCopy 操作..."),
    "Log_AnalyzingRoboCopy": ("Analyzing RoboCopy operation...", "正在分析 RoboCopy 操作..."),
    "Log_OpCanceled": ("RoboCopy operation canceled.", "RoboCopy 操作已取消。"),
    # ChoTaskQManager.cs
    "Msg_MissingTaskFilePath": ("Missing task file path.", "缺少任务文件路径。"),
    "Msg_TaskFileNotExist": ("'{0}' task file path does not exists.", "任务文件路径 '{0}' 不存在。"),
    # ChoPropertyGridCustomEditors.cs
    "Prompt_DeleteOriginals": ("Would like to delete the original file(s) after transferring the copies to the new location?", "复制到新位置后，是否删除原始文件？"),
    "Prompt_DeleteOriginalsFolders": ("Would like to delete the original file(s) / folder(s) after transferring the copies to the new location?", "复制到新位置后，是否删除原始文件和文件夹？"),
    # App.xaml.cs (tray icon menu)
    "Tray_LaunchNewInstance": ("Launch New Instance", "启动新实例"),
    "Tray_RunAsAdministrator": ("Run as Administrator", "以管理员身份运行"),
    "Tray_RegisterShellExtensions": ("Register Shell Extensions", "注册资源管理器右键扩展"),
    "Tray_UnregisterShellExtensions": ("Unregister Shell Extensions", "取消资源管理器右键扩展"),
    "Tray_Running": ("{0} is running...", "{0} 正在运行..."),
}

MW = "MainWindow.xaml.cs"
REPLACEMENTS = [
    # --- MainWindow.xaml.cs -------------------------------------------------
    (MW, 'private string _defaultAppStatusText = "Ready";',
         'private string _defaultAppStatusText = Strings.Ui_Ready;', 1),
    (MW, 'MessageBox.Show($"File `{_selectedBackupTaskFilePath}` does not exists.", Caption',
         'MessageBox.Show(Loc.F("Msg_FileDoesNotExist", _selectedBackupTaskFilePath), Caption', 1),
    (MW, 'private string _sourceDirTooltip = "Source directory.";',
         'private string _sourceDirTooltip = Strings.Tooltip_SourceDirectory;', 1),
    (MW, 'private string _backupTaskDirTooltip = "Backup Tasks directory.";',
         'private string _backupTaskDirTooltip = Strings.Tooltip_BackupTasksDirectory;', 1),
    (MW, 'SourceDirTooltip = "Source directory.";',
         'SourceDirTooltip = Strings.Tooltip_SourceDirectory;', 1),
    (MW, 'SourceDirTooltip = $"Direcory not exists.";',
         'SourceDirTooltip = Strings.Tooltip_DirectoryNotExists;', 1),
    (MW, 'BackupTaskDirTooltip = "Backup Tasks directory.";',
         'BackupTaskDirTooltip = Strings.Tooltip_BackupTasksDirectory;', 1),
    (MW, 'BackupTaskDirTooltip = $"Direcory not exists.";',
         'BackupTaskDirTooltip = Strings.Tooltip_DirectoryNotExists;', 1),
    (MW, 'PropertyGridTooltip = "Grid will be hidden while task running.";',
         'PropertyGridTooltip = Strings.Tooltip_GridHiddenWhileRunning;', 1),
    (MW, 'dialog.Title = "Choose source folder...";',
         'dialog.Title = Strings.Dlg_ChooseSourceFolder;', 1),
    (MW, 'Description = "Choose source folder...",',
         'Description = Strings.Dlg_ChooseSourceFolder,', 1),
    (MW, 'dialog.Title = "Choose copy/move folder to...";',
         'dialog.Title = Strings.Dlg_ChooseDestFolder;', 1),
    (MW, 'Description = "Choose copy/move folder to...",',
         'Description = Strings.Dlg_ChooseDestFolder,', 1),
    (MW, 'dialog.Title = "Choose Backup Tasks folder...";',
         'dialog.Title = Strings.Dlg_ChooseBackupTasksFolder;', 1),
    (MW, 'Description = "Choose Backup Tasks folder...",',
         'Description = Strings.Dlg_ChooseBackupTasksFolder,', 1),
    (MW, 'RobocopyProgresssText = "Analyzing RoboCopy operation...";',
         'RobocopyProgresssText = Strings.Msg_AnalyzingRoboCopy;', 1),
    (MW, 'RobocopyProgresssText = $"Copied {e._runningFileCount:N0} of {e._totalFileCount:N0} files; Copied {ChoFileSizeFormatter.FormatSize(e._runningBytes)} of {ChoFileSizeFormatter.FormatSize(e._totalBytes)}";',
         'RobocopyProgresssText = Loc.F("Status_CopiedProgress", e._runningFileCount, e._totalFileCount, ChoFileSizeFormatter.FormatSize(e._runningBytes), ChoFileSizeFormatter.FormatSize(e._totalBytes));', 1),
    (MW, 'RobocopyProgresssText = $"Moved {e._runningFileCount:N0} of {e._totalFileCount:N0} files; Moved {ChoFileSizeFormatter.FormatSize(e._runningBytes)} of {ChoFileSizeFormatter.FormatSize(e._totalBytes)}";',
         'RobocopyProgresssText = Loc.F("Status_MovedProgress", e._runningFileCount, e._totalFileCount, ChoFileSizeFormatter.FormatSize(e._runningBytes), ChoFileSizeFormatter.FormatSize(e._totalBytes));', 1),
    (MW, 'if (RobocopyProgresssText == "Analyzing roboopy operation...")',
         'if (RobocopyProgresssText == Strings.Msg_AnalyzingRoboCopy)', 1),
    (MW, 'MessageBox.Show("Are you sure you wish to remove original file{s}? This CANNOT be undone!", Caption',
         'MessageBox.Show(Strings.Msg_ConfirmRemoveOriginalFiles, Caption', 1),
    (MW, 'MessageBox.Show("Are you sure you wish to remove original file{s} / folder(s)? This CANNOT be undone!", Caption',
         'MessageBox.Show(Strings.Msg_ConfirmRemoveOriginalFilesFolders, Caption', 1),
    (MW, 'MessageBox.Show(@"Are you sure you want to stop the operation?", Caption',
         'MessageBox.Show(Strings.Msg_ConfirmStopOperation, Caption', 1),
    (MW, 'msg = "Do you want to save settings changes to untitled?";',
         'msg = Strings.Msg_SaveUntitled;', 1),
    (MW, 'msg = "Do you want to save settings changes to \'{0}\'?".FormatString(Path.GetFileName(SettingsFilePath));',
         'msg = Loc.F("Msg_SaveTo", Path.GetFileName(SettingsFilePath));', 1),
    (MW, 'dlg.Filter = "EazyCopy files|*{0}".FormatString(AppHost.AppFileExt);',
         'dlg.Filter = Loc.F("Dlg_FilterEazyCopyFiles", AppHost.AppFileExt);', 2),
    (MW, 'MessageBox.Show("Failed saving settings to file. {0}".FormatString(ex.Message), Caption',
         'MessageBox.Show(Loc.F("Msg_FailedSaving", ex.Message), Caption', 1),
    (MW, 'MessageBox.Show($"Failed to load `{Path.GetFileName(settingsFileName)}` task. {errMsg}",',
         'MessageBox.Show(Loc.F("Msg_FailedLoadingTask", Path.GetFileName(settingsFileName), errMsg),', 1),
    (MW, 'MessageBox.Show("File operation is in progress. Are you sure want to close the application?", Caption',
         'MessageBox.Show(Strings.Msg_CloseWhileRunning, Caption', 1),
    (MW, 'MessageBox.Show("Are you sure want to close the application?", Caption',
         'MessageBox.Show(Strings.Msg_ConfirmClose, Caption', 1),
    (MW, 'onSuccess: t => UpdateStatus($"`{t.TaskName}` task queued successfully.", null),',
         'onSuccess: t => UpdateStatus(Loc.F("Msg_TaskQueued", t.TaskName), null),', 1),
    (MW, 'onFailure: (t, e) => UpdateStatus($"`{t}` task failed to queue.", null)',
         'onFailure: (t, e) => UpdateStatus(Loc.F("Msg_TaskQueueFailed", t), null)', 1),
    (MW, 'MessageBox.Show($"Are you sure you want to delete `{Path.GetFileNameWithoutExtension(SelectedBackupTaskFilePath)}` task?",',
         'MessageBox.Show(Loc.F("Msg_ConfirmDeleteTask", Path.GetFileNameWithoutExtension(SelectedBackupTaskFilePath)),', 1),
    (MW, 'MessageBox.Show($"Failed to delete `{Path.GetFileName(SelectedBackupTaskFilePath)}` task. {ex.Message}",',
         'MessageBox.Show(Loc.F("Msg_FailedDeleteTask", Path.GetFileName(SelectedBackupTaskFilePath), ex.Message),', 1),
    (MW, 'MessageBox.Show($"Failed to clone `{Path.GetFileName(SelectedBackupTaskFilePath)}` task. {ex.Message}",',
         'MessageBox.Show(Loc.F("Msg_FailedCloneTask", Path.GetFileName(SelectedBackupTaskFilePath), ex.Message),', 1),
    (MW, 'obj.ErrorMessage = "Operation terminated by application shutdown.";',
         'obj.ErrorMessage = Strings.Msg_OperationTerminatedByShutdown;', 1),
    (MW, 'MessageBox.Show($"Are you sure you want to remove `{Path.GetFileName(_selectedTaskQueueItem.TaskName)}` task?",',
         'MessageBox.Show(Loc.F("Msg_ConfirmRemoveTask", Path.GetFileName(_selectedTaskQueueItem.TaskName)),', 1),
    (MW, 'MessageBox.Show($"Failed to remove `{Path.GetFileName(_selectedTaskQueueItem.TaskName)}` task. {ex.Message}",',
         'MessageBox.Show(Loc.F("Msg_FailedRemoveTask", Path.GetFileName(_selectedTaskQueueItem.TaskName), ex.Message),', 1),

    # --- App.xaml.cs --------------------------------------------------------
    ("App.xaml.cs", 'new System.Windows.Forms.ToolStripMenuItem("Launch New Instance",',
     'new System.Windows.Forms.ToolStripMenuItem(Strings.Tray_LaunchNewInstance,', 1),
    ("App.xaml.cs", '"Run as Administrator",', 'Strings.Tray_RunAsAdministrator,', 1),
    ("App.xaml.cs", '"Register Shell Extensions",', 'Strings.Tray_RegisterShellExtensions,', 1),
    ("App.xaml.cs", '"Unregister Shell Extensions",', 'Strings.Tray_UnregisterShellExtensions,', 1),
    ("App.xaml.cs", '_defaultBalloonTipText = "{0} is running...".FormatString(ChoGlobalApplicationSettings.Me.ApplicationName);',
     '_defaultBalloonTipText = Loc.F("Tray_Running", ChoGlobalApplicationSettings.Me.ApplicationName);', 1),
    ("App.xaml.cs", 'using ChoEazyCopy.Properties;', 'using ChoEazyCopy.Properties;\nusing ChoEazyCopy.Localization;', 1),

    # --- ChoRoboCopyManager.cs ---------------------------------------------
    ("ChoRoboCopyManager.cs", '"Starting RoboCopy operation..."', 'Strings.Log_StartingRoboCopy', 1),
    ("ChoRoboCopyManager.cs", '$"Starting RoboCopy operations..."', 'Strings.Log_StartingRoboCopyOps', 1),
    ("ChoRoboCopyManager.cs", '$"Executing pre-process commands..."', 'Strings.Log_ExecutingPreCommands', 1),
    ("ChoRoboCopyManager.cs", '$"SKIP: Executing pre-process commands..."', 'Strings.Log_SkipPreCommands', 1),
    ("ChoRoboCopyManager.cs", '$"Executing post-process commands..."', 'Strings.Log_ExecutingPostCommands', 1),
    ("ChoRoboCopyManager.cs", '$"SKIP: Executing post-process commands..."', 'Strings.Log_SkipPostCommands', 1),
    ("ChoRoboCopyManager.cs", '$"RoboCopy operations failed."', 'Strings.Log_OpsFailed', 2),
    ("ChoRoboCopyManager.cs", '"RoboCopy operations failed."', 'Strings.Log_OpsFailed', 4),
    ("ChoRoboCopyManager.cs", '$"RoboCopy operations completed successfully."', 'Strings.Log_OpsCompleted', 1),
    ("ChoRoboCopyManager.cs", '"RoboCopy operation completed successfully."', 'Strings.Log_OpCompleted', 2),
    ("ChoRoboCopyManager.cs", '$"RoboCopy operations cancelled by user."', 'Strings.Log_OpsCancelled', 1),
    ("ChoRoboCopyManager.cs", '"RoboCopy operations cancelled by user."', 'Strings.Log_OpsCancelled', 2),
    ("ChoRoboCopyManager.cs", '"RoboCopy operation canceled by user."', 'Strings.Log_OpCancelled', 4),
    ("ChoRoboCopyManager.cs", '"RoboCopy operation failed."', 'Strings.Log_OpFailed', 2),
    ("ChoRoboCopyManager.cs", '"Performing RoboCopy operation..."', 'Strings.Log_PerformingRoboCopy', 2),
    ("ChoRoboCopyManager.cs", '"Analyzing RoboCopy operation..."', 'Strings.Log_AnalyzingRoboCopy', 2),
    ("ChoRoboCopyManager.cs", '"RoboCopy operation canceled."', 'Strings.Log_OpCanceled', 3),
    ("ChoRoboCopyManager.cs", 'using System.Linq;', 'using System.Linq;\nusing ChoEazyCopy.Properties;', 1),

    # --- ChoTaskQManager.cs -------------------------------------------------
    ("ChoTaskQManager.cs", 'throw new ApplicationException("Missing task file path.");',
     'throw new ApplicationException(Strings.Msg_MissingTaskFilePath);', 1),
    ("ChoTaskQManager.cs", 'throw new ApplicationException($"\'{taskQueueItem.TaskFilePath}\' task file path does not exists.");',
     'throw new ApplicationException(Loc.F("Msg_TaskFileNotExist", taskQueueItem.TaskFilePath));', 1),
    ("ChoTaskQManager.cs", 'using System.Threading.Tasks;',
     'using System.Threading.Tasks;\nusing ChoEazyCopy.Properties;\nusing ChoEazyCopy.Localization;', 1),

    # --- ChoPropertyGridCustomEditors.cs ------------------------------------
    ("ChoPropertyGridCustomEditors.cs",
     'MessageBox.Show("Would like to delete the original file(s) after transferring the copies to the new location?", MainWindow.Caption',
     'MessageBox.Show(Strings.Prompt_DeleteOriginals, MainWindow.Caption', 1),
    ("ChoPropertyGridCustomEditors.cs",
     'MessageBox.Show("Would like to delete the original file(s) / folder(s) after transferring the copies to the new location?", MainWindow.Caption',
     'MessageBox.Show(Strings.Prompt_DeleteOriginalsFolders, MainWindow.Caption', 1),
    ("ChoPropertyGridCustomEditors.cs", 'using System.Windows.Threading;',
     'using System.Windows.Threading;\nusing ChoEazyCopy.Properties;', 1),
]


def main():
    entries = json.load(open(STRINGS, encoding="utf-8"))
    for k, (en, zh) in NEW_KEYS.items():
        if k in entries:
            assert entries[k]["en"] == en, (k, entries[k])
        else:
            entries[k] = {"en": en, "zh": zh}
    json.dump(entries, open(STRINGS, "w", encoding="utf-8", newline="\n"),
              ensure_ascii=False, indent=1, sort_keys=True)

    cache = {}
    for fname, old, new, expect in REPLACEMENTS:
        path = os.path.join(ROOT, fname)
        if path not in cache:
            raw = open(path, "rb").read()
            cache[path] = [raw.startswith(b"\xef\xbb\xbf"), raw.decode("utf-8-sig")]
        bom, text = cache[path]
        cnt = text.count(old)
        if cnt != expect:
            raise SystemExit("%s: expected %d of %r, found %d" % (fname, expect, old[:60], cnt))
        cache[path][1] = text.replace(old, new)

    for path, (bom, text) in cache.items():
        data = text.encode("utf-8")
        if bom:
            data = b"\xef\xbb\xbf" + data
        open(path, "wb").write(data)
        print("patched", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
