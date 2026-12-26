pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls

AbstractButton {
    id: root

    required property var tones
    implicitHeight: 172
    text: tones.name
    Accessible.role: Accessible.RadioButton
    Accessible.checked: checked

    background: Rectangle {
        radius: 24
        color: root.tones.background
        border.color: root.activeFocus || root.checked || root.hovered ? root.tones.primary : root.tones.outline
        border.width: root.activeFocus ? 3 : root.checked ? 2 : 1
    }

    contentItem: Item {
        Rectangle {
            anchors.fill: parent
            anchors.margins: 12
            anchors.bottomMargin: 48
            radius: 12
            color: root.tones.surface
            clip: true

            Rectangle {
                anchors.centerIn: parent
                width: parent.width * 0.7
                height: 54
                radius: 14
                color: root.tones.surfaceVariant

                Column {
                    anchors.centerIn: parent
                    spacing: 8
                    width: parent.width * 0.72

                    Rectangle {
                        width: parent.width * 0.6
                        height: 6
                        radius: 3
                        color: root.tones.primary
                    }
                    Rectangle {
                        width: parent.width
                        height: 4
                        radius: 2
                        color: root.tones.surfaceVariantText
                    }
                }
            }
        }
        Text {
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 14
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.text
            font.family: "Beonux Sans"
            font.pixelSize: 15
            font.weight: Font.DemiBold
            color: root.tones.surfaceText
        }
        Rectangle {
            visible: root.checked
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.margins: 18
            width: 10
            height: 10
            radius: 5
            color: root.tones.primary
        }
    }
}
