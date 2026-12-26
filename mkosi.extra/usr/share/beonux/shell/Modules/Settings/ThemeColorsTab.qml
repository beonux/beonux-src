pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Modules.Settings.Widgets
import "../../Common/Beonux.js" as Beonux

Item {
    property var parentModal: null
    property bool pageActive: false

    SettingsPage {
        SettingsCard {
            tab: "theme"
            title: I18n.tr("Appearance")
            settingKey: "themeColor"
            iconName: "palette"

            Row {
                width: parent.width
                spacing: 12
                Repeater {
                    model: [false, true]

                    Finish {
                        required property bool modelData
                        width: Math.max(0, (parent.width - 12) / 2)
                        tones: Beonux.palette(modelData, Theme.strongContrast)
                        checked: Theme.isLightMode === modelData
                        onClicked: Theme.setLightMode(modelData, true, !Theme.reduceMotion)
                    }
                }
            }
        }

        SettingsCard {
            tab: "theme"
            title: I18n.tr("Accessibility")
            settingKey: "ceramicPreferences"
            iconName: "visibility"

            SettingsToggleRow {
                text: I18n.tr("Increase contrast")
                checked: Theme.ceramicPreferences.increaseContrast
                onToggled: value => Theme.ceramicPreferences.increaseContrast = value
            }
            SettingsToggleRow {
                text: I18n.tr("Reduce transparency")
                checked: Theme.ceramicPreferences.reduceTransparency
                onToggled: value => Theme.ceramicPreferences.reduceTransparency = value
            }
            SettingsToggleRow {
                text: I18n.tr("Reduce motion")
                checked: Theme.ceramicPreferences.reduceMotion
                onToggled: value => Theme.ceramicPreferences.reduceMotion = value
            }
        }
    }
}
