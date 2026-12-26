pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import qs.Common

Singleton {
    id: root

    readonly property bool useDefault: Theme.fontFamily === Theme.defaultFontFamily
    readonly property var installed: Qt.fontFamilies()
    readonly property string caption: useDefault ? "Beonux Sans Caption" : Theme.fontFamily
    readonly property string compact: useDefault ? "Beonux Sans Compact" : Theme.fontFamily

    function bundled(family: string, filename: string): url {
        if (!useDefault || installed.includes(family))
            return "";
        return Qt.resolvedUrl("../assets/fonts/beonux-sans/" + filename + ".ttf");
    }

    FontLoader { source: root.bundled("Beonux Sans Caption", "beonux-sans-caption") }
    FontLoader { source: root.bundled("Beonux Sans Caption", "beonux-sans-caption-italic") }
    FontLoader { source: root.bundled("Beonux Sans Compact", "beonux-sans-compact") }
    FontLoader { source: root.bundled("Beonux Sans Compact", "beonux-sans-compact-italic") }
}
