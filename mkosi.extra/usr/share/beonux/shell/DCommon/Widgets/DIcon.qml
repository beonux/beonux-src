import QtQuick
import Qt5Compat.GraphicalEffects
import "Symbols.js" as Symbols
import qs.DCommon.Common

// A Beonux drawing by name, in one colour. A name without a drawing shows a puzzle piece.
Item {
    id: root

    property string name: ""
    property int size: Math.round(Style.fontSizeMedium)
    property color color: Style.surfaceText
    property bool smoothTransform: false
    // Accepted from plugins written for the icon font; the drawings have one weight.
    property bool filled: false
    property real fill: filled ? 1.0 : 0.0
    property int grade: 0
    property int weight: 400

    implicitWidth: size
    implicitHeight: size

    Image {
        anchors.centerIn: parent
        width: root.size
        height: width
        sourceSize: Qt.size(width, height)
        source: Symbols.path(root.name) || (root.name ? Symbols.path("extension") : "")
        layer.enabled: status === Image.Ready
        layer.smooth: root.smoothTransform
        layer.effect: ColorOverlay {
            color: root.color
        }
    }
}
