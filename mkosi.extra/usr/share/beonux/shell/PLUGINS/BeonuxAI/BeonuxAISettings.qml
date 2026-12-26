import QtQuick
import QtQuick.Controls
import Quickshell
import qs.Widgets

Column {
    id: root
    spacing: 12

    property var pluginService: null
    property bool allowFileRead: true
    property bool allowSettingsWrite: false
    property string excludedPathInput: ""

    DLabel {
        text: "Beonux Local AI & Shared Search Permissions"
        font.pixelSize: 16
        font.bold: true
    }

    CheckBox {
        text: "Allow Assistant & Search to read non-excluded home files"
        checked: root.allowFileRead
        onToggled: {
            root.allowFileRead = checked
            Quickshell.execDetached(["beonux-assist", "policy", "--allow-read", checked ? "true" : "false"])
        }
    }

    CheckBox {
        text: "Allow Assistant to modify system settings (when requested)"
        checked: root.allowSettingsWrite
        onToggled: {
            root.allowSettingsWrite = checked
            Quickshell.execDetached(["beonux-assist", "policy", "--allow-write", checked ? "true" : "false"])
        }
    }

    Row {
        spacing: 8
        TextField {
            id: exclField
            placeholderText: "Exclude path or glob (e.g. ~/Private)"
            width: 260
            text: root.excludedPathInput
            onTextChanged: root.excludedPathInput = text
        }
        Button {
            text: "Exclude"
            onClicked: {
                if (root.excludedPathInput.trim().length > 0) {
                    Quickshell.execDetached(["beonux-assist", "policy", "--exclude", root.excludedPathInput.trim()])
                    root.excludedPathInput = ""
                }
            }
        }
    }
}
