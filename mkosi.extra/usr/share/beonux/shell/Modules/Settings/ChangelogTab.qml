import QtQuick
import qs.Common
import qs.Services
import qs.DCommon.Widgets
import qs.Widgets
import qs.Modules.Settings.Widgets

Item {
    id: root

    Ref {
        service: SystemUpdateService
        modules: ["releases"]
    }

    readonly property var releases: SystemUpdateService.releases?.releases ?? []
    property int selectedIndex: Math.max(0, releases.indexOf(SystemUpdateService.notesRelease))
    readonly property var selectedRelease: releases.length > selectedIndex ? releases[selectedIndex] : null
    readonly property bool feedMissing: releases.length === 0

    SettingsPage {
        SettingsDeferred {
            SettingsCard {
                width: parent.width
                settingKey: "softwareUpdatesChangelog"
                tags: ["changelog", "release", "notes", "highlights"]

                SettingsRow {
                    visible: root.feedMissing
                    iconName: "auto_awesome"
                    title: I18n.tr("beonux-shell 0.0.1 — Dusk")
                    subtitle: I18n.tr("Initial Beonux desktop shell release: Dusk & Porcelain themes, Beonux Ceramic icons, 4K Golden-Ratio Fold wallpapers, quiet bar, floating dock, and niri v26.04 integration.")

                    DButton {
                        anchors.verticalCenter: parent.verticalCenter
                        text: I18n.tr("View on GitHub")
                        iconName: "open_in_new"
                        backgroundColor: SettingsMetrics.controlSurface
                        textColor: Theme.surfaceText
                        onClicked: Qt.openUrlExternally("https://github.com/sebastienrousseau/beonux-shell/releases")
                    }
                }

                SettingsRow {
                    visible: !root.feedMissing
                    body: DFilterChips {
                        width: parent.width
                        model: root.releases.map(r => "v" + r.version)
                        currentIndex: root.selectedIndex
                        showCheck: false
                        showCounts: false
                        onSelectionChanged: index => root.selectedIndex = index
                    }
                }

                SettingsRow {
                    visible: !root.feedMissing
                    paddingV: SettingsMetrics.heroPadding
                    body: ReleaseNotesCard {
                        width: parent.width
                        release: root.selectedRelease
                    }
                }
            }
        }
    }
}
