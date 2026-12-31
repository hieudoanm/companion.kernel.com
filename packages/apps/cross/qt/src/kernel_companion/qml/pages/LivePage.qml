import QtQuick
import QtQuick.Layouts
import "../components"

ColumnLayout {
    spacing: 16

    RowLayout {
        Layout.fillWidth: true
        Layout.preferredHeight: 92
        Layout.maximumHeight: 92
        Layout.minimumHeight: 92
        spacing: 14

        MetricCard {
            Layout.fillWidth: true
            Layout.fillHeight: true
            label: "Long-channel response"
            value: session.longResponse
            detail: session.validChannels + " valid optical channels · higher-order moments are more brain-sensitive"
            meterColor: theme.seriesPrimary
        }
        MetricCard {
            Layout.fillWidth: true
            Layout.fillHeight: true
            label: "Coupling"
            value: session.coupling
            detail: session.activeModules + " active modules passing quality checks"
            meterColor: session.coupling >= 75 ? theme.success : theme.warning
        }
        MetricCard {
            Layout.fillWidth: true
            Layout.fillHeight: true
            label: "Optical coverage"
            value: session.opticalQuality
            detail: session.channelCount + " source-detector channels"
            meterColor: theme.seriesSecondary
        }
        MetricCard {
            Layout.fillWidth: true
            Layout.fillHeight: true
            label: "EEG contact"
            value: session.eegQuality
            detail: "Mean contact-quality fraction across populated channels"
            meterColor: session.eegQuality >= 75 ? theme.success : theme.warning
        }
    }

    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 48
        radius: 11
        color: theme.surface
        border.width: 1
        border.color: theme.border

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 15
            anchors.rightMargin: 15
            spacing: 14
            Text {
                text: "Marker"
                color: theme.textSecondary
                font.pixelSize: 11
                font.weight: Font.Medium
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 28
                radius: 7
                color: theme.surfaceAlt
                border.width: 1
                border.color: markerInput.activeFocus ? theme.accent : theme.line
                TextInput {
                    id: markerInput
                    anchors.fill: parent
                    anchors.leftMargin: 8
                    anchors.rightMargin: 8
                    verticalAlignment: TextInput.AlignVCenter
                    color: theme.text
                    font.pixelSize: 11
                    clip: true
                    Keys.onReturnPressed: markerButton.clicked()
                    Keys.onEnterPressed: markerButton.clicked()
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        visible: !markerInput.text
                        text: "Label the moment — eyes closed, task onset, artifact…"
                        color: theme.textMuted
                        font.pixelSize: 11
                    }
                }
            }
            ActionButton {
                id: markerButton
                Layout.preferredWidth: 96
                compact: true
                text: "Drop"
                onClicked: {
                    var label = markerInput.text.trim()
                    session.addMarker(label.length ? label : "manual marker")
                    markerInput.text = ""
                }
            }
            ActionButton {
                Layout.preferredWidth: 50
                compact: true
                text: "Rest"
                onClicked: session.addMarker("rest")
            }
            ActionButton {
                Layout.preferredWidth: 50
                compact: true
                text: "Task"
                onClicked: session.addMarker("task")
            }
            ActionButton {
                Layout.preferredWidth: 62
                compact: true
                text: "Artifact"
                onClicked: session.addMarker("artifact")
            }
            Text {
                text: session.sampleCount + " optical samples"
                color: theme.textMuted
                font.pixelSize: 11
                Layout.preferredWidth: 108
                horizontalAlignment: Text.AlignRight
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 16

        Panel {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredWidth: 2

            ColumnLayout {
                anchors.fill: parent
                spacing: 10
                RowLayout {
                    Layout.fillWidth: true
                    Column {
                        Layout.fillWidth: true
                        Text { text: "TD-fNIRS moment change"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Normalized red-wavelength ΔOD from diverse long source-detector channels"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    Text {
                        text: "mean-time Δ " + session.meanTimeShift.toFixed(1) + " ps · variance Δ " + session.varianceShift.toFixed(1) + "%"
                        color: theme.textMuted
                        font.pixelSize: 11
                    }
                }
                EegCanvas {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    series: session.opticalSeries
                }
                Text {
                    text: "Higher moments and longer source-detector separations generally weight deeper tissue more strongly; these traces remain moment-domain operator cues."
                    color: theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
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
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 10
                    Column {
                        Layout.fillWidth: true
                        Text { text: "Integrated EEG"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Voltage traces from populated channels"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    EegCanvas {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        series: session.eegSeries
                    }
                }
            }

            Panel {
                Layout.fillWidth: true
                Layout.preferredHeight: 150

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8
                    RowLayout {
                        Layout.fillWidth: true
                        Text { text: "Module coupling"; color: theme.text; font.pixelSize: 13; font.weight: Font.DemiBold }
                        Item { Layout.fillWidth: true }
                        Text { text: session.activeModules + " active"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    ModuleHeadMap {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        modules: session.geometryModel
                        selectedModule: session.selectedModule
                        onModuleSelected: function(module) { session.selectModule(module) }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: session.selectedModuleSummary
                        color: theme.textMuted
                        font.pixelSize: 9
                        elide: Text.ElideRight
                    }
                }
            }
        }
    }
}
