import QtQuick
import QtQuick.Layouts
import "../components"

RowLayout {
    spacing: 16

    Panel {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 2

        ColumnLayout {
            anchors.fill: parent
            spacing: 12

            RowLayout {
                Layout.fillWidth: true
                Column {
                    Layout.fillWidth: true
                    Text { text: "Sensor-space module geometry"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: session.geometryStatus + " · click a module to inspect channel participation"; color: theme.textMuted; font.pixelSize: 11 }
                }
                Rectangle {
                    Layout.preferredWidth: 104
                    Layout.preferredHeight: 28
                    radius: 14
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: theme.border
                    Text {
                        anchors.centerIn: parent
                        text: session.activeModules + " active"
                        color: theme.textSecondary
                        font.pixelSize: 11
                        font.weight: Font.Medium
                    }
                }
            }

            ModuleHeadMap {
                Layout.fillWidth: true
                Layout.fillHeight: true
                modules: session.geometryModel
                selectedModule: session.selectedModule
                onModuleSelected: function(module) { session.selectModule(module) }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 14
                Row {
                    spacing: 6
                    Rectangle { width: 9; height: 9; radius: 4; color: theme.successSoft; border.width: 1; border.color: theme.successBorder }
                    Text { text: ">75% retained"; color: theme.textMuted; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                }
                Row {
                    spacing: 6
                    Rectangle { width: 9; height: 9; radius: 4; color: theme.warningSoft; border.width: 1; border.color: theme.warningBorder }
                    Text { text: "40–75%"; color: theme.textMuted; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                }
                Row {
                    spacing: 6
                    Rectangle { width: 9; height: 9; radius: 4; color: theme.surfaceAlt; border.width: 1; border.color: theme.warning }
                    Text { text: "low quality"; color: theme.textMuted; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                }
                Item { Layout.fillWidth: true }
                Text {
                    text: "Projection only — not anatomy or source localization"
                    color: theme.textMuted
                    font.pixelSize: 10
                }
            }
        }
    }

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 1
        spacing: 16

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 154

            ColumnLayout {
                anchors.fill: parent
                spacing: 8
                Text { text: "Selected module"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                Text {
                    text: "M" + (session.selectedModule < 10 ? "0" : "") + session.selectedModule
                    color: theme.text
                    font.pixelSize: 28
                    font.weight: Font.DemiBold
                }
                Text {
                    Layout.fillWidth: true
                    text: session.selectedModuleSummary
                    color: theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text {
                    Layout.fillWidth: true
                    text: "Links count source or detector participation; cross-module channels can contribute to both modules."
                    color: theme.textMuted
                    font.pixelSize: 9
                    wrapMode: Text.WordWrap
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 12
                Column {
                    Layout.fillWidth: true
                    Text { text: "Source-detector separation classes"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Geometry-derived channel composition; longer separations generally weight deeper tissue more strongly"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }
                SeparationBars {
                    Layout.fillWidth: true
                    rows: session.separationModel
                }
                Item { Layout.fillHeight: true }
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: separationNote.implicitHeight + 18
                    radius: 9
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: theme.border
                    Text {
                        id: separationNote
                        anchors.fill: parent
                        anchors.margins: 9
                        text: "Sensor-space diagnostics describe measurement geometry and quality. They do not localize cortical activity or convert moments to hemoglobin concentrations."
                        color: theme.textMuted
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }
    }
}
