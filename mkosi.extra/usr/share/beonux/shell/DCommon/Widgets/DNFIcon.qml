import QtQuick
import qs.DCommon.Common

// A Beonux drawing for a kind of file, or for the sun and moon.
Item {
    id: root

    property string name: ""
    property int size: Style.fontSizeMedium
    property color color: Style.surfaceText
    property bool smoothTransform: false

    width: size
    height: size
    visible: name.length > 0

    readonly property var kinds: ({
            "rs": "code",
            "dart": "code",
            "go": "code",
            "py": "code",
            "js": "code",
            "jsx": "code",
            "ts": "code",
            "tsx": "code",
            "java": "code",
            "c": "code",
            "cpp": "code",
            "cxx": "code",
            "h": "code",
            "hpp": "code",
            "cs": "code",
            "html": "code",
            "htm": "code",
            "css": "code",
            "scss": "code",
            "less": "code",
            "json": "code",
            "jsonc": "code",
            "xml": "code",
            "makefile": "code",
            "yaml": "settings",
            "yml": "settings",
            "toml": "settings",
            "ini": "settings",
            "conf": "settings",
            "cfg": "settings",
            "tf": "settings",
            "tfvars": "settings",
            "sh": "terminal",
            "bash": "terminal",
            "zsh": "terminal",
            "fish": "terminal",
            "ps1": "terminal",
            "bat": "terminal",
            "sql": "storage",
            "csv": "view_module",
            "tsv": "view_module",
            "xls": "view_module",
            "xlsx": "view_module",
            "ico": "image",
            "mp3": "music_note",
            "wav": "music_note",
            "flac": "music_note",
            "ogg": "music_note",
            "mp4": "movie",
            "mkv": "movie",
            "webm": "movie",
            "mov": "movie",
            "zip": "folder_zip",
            "tar": "folder_zip",
            "gz": "folder_zip",
            "bz2": "folder_zip",
            "7z": "folder_zip",
            "docker": "deployed_code",
            "dockerfile": "deployed_code",
            "folder": "folder"
        })
    readonly property bool sky: name === "sunrise" || name === "sunset" || name.startsWith("moon_")

    function getIconForFile(fileName) {
        if (fileName.toLowerCase().startsWith("dockerfile"))
            return "docker";
        return fileName.split('.').pop() || "";
    }

    DIcon {
        anchors.centerIn: parent
        name: root.sky ? root.name : root.kinds[root.name] ?? "description"
        size: root.size
        color: root.color
        smoothTransform: root.smoothTransform
    }
}
