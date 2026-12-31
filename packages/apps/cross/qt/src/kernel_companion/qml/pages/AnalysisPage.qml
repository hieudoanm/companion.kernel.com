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
            spacing: 14

            RowLayout {
                Layout.fillWidth: true
                Column {
                    Layout.fillWidth: true
                    Text { text: "Moment-response trend"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Normalized long-separation optical-change heuristic over the session"; color: theme.textMuted; font.pixelSize: 11 }
                }
                ActionButton {
                    Layout.preferredWidth: 86
                    text: "Export"
                    enabled: !session.deviceBusy
                    onClicked: session.exportSession()
                }
            }

            TrendChart {
                Layout.fillWidth: true
                Layout.fillHeight: true
                values: session.responseTrend
                markers: session.trendMarkers
                lineColor: theme.seriesPrimary
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 110
                radius: 10
                color: theme.surfaceAlt
                border.width: 1
                border.color: theme.border
                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 20
                    Column {
                        Layout.fillWidth: true
                        spacing: 4
                        Text { text: "Long-channel response"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: Math.round(session.longResponse) + "%"; color: theme.text; font.pixelSize: 24; font.weight: Font.DemiBold }
                        Text { text: "≥20 mm separations where available"; color: theme.textMuted; font.pixelSize: 10 }
                    }
                    Column {
                        Layout.fillWidth: true
                        spacing: 4
                        Text { text: "Scalp-sensitive response"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: Math.round(session.scalpResponse) + "%"; color: theme.text; font.pixelSize: 24; font.weight: Font.DemiBold }
                        Text { text: "short separations / lower depth weighting"; color: theme.textMuted; font.pixelSize: 10 }
                    }
                    Column {
                        Layout.fillWidth: true
                        spacing: 4
                        Text { text: "Moment shifts"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: session.meanTimeShift.toFixed(1) + " ps mean"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                        Text { text: session.varianceShift.toFixed(1) + "% variance"; color: theme.textSecondary; font.pixelSize: 11 }
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: "Interpretation guardrail: this view compares moment-domain changes across depth-sensitive channel classes. It does not convert to HbO/HbR, does not localize cortex, and should be compared with short-channel physiological confounds before inference."
                color: theme.textMuted
                font.pixelSize: 11
                wrapMode: Text.WordWrap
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
                spacing: 12
                Column {
                    Layout.fillWidth: true
                    Text { text: "Integrated EEG spectrum"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Relative 1–30 Hz Welch band power"; color: theme.textMuted; font.pixelSize: 11 }
                }
                BandBars {
                    Layout.fillWidth: true
                    bands: session.bandModel
                }
                Item { Layout.fillHeight: true }
                Text {
                    Layout.fillWidth: true
                    text: "The EEG array is 32-wide in the Kernel SDK. Unpopulated channels are excluded rather than interpreted as signal."
                    color: theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 178

            EventTimeline {
                anchors.fill: parent
                events: session.eventModel
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 238

            ColumnLayout {
                anchors.fill: parent
                spacing: 7
                Text { text: "Session inventory"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Optical channels"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.channelCount; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Valid optical channels"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.validChannels; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Optical samples"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.sampleCount; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Optical rate / classes"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.opticalRate.toFixed(2) + " Hz · " + session.longChannels + "L/" + session.shortChannels + "S"; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "EEG samples / rate"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eegSampleCount + " · " + session.eegRate.toFixed(0) + " Hz"; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Events"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eventCount; color: theme.text; font.pixelSize: 11; font.weight: Font.DemiBold }
                }
                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }
                Text { text: "Last export"; color: theme.textSecondary; font.pixelSize: 11 }
                Text {
                    Layout.fillWidth: true
                    text: session.lastExportPath || "No export yet"
                    color: session.lastExportPath ? theme.accent : theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WrapAnywhere
                }
            }
        }
    }
}
