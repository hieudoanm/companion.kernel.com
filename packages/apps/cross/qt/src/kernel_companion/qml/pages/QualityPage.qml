import QtQuick
import QtQuick.Layouts
import "../components"

RowLayout {
    id: qualityPage
    spacing: 16

    function severityColor(severity) {
        if (severity === "critical") return theme.error
        if (severity === "warning") return theme.warning
        if (severity === "info") return theme.info
        return theme.success
    }

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 2
        spacing: 16

        Panel {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 12

                RowLayout {
                    Layout.fillWidth: true
                    Column {
                        Layout.fillWidth: true
                        Text { text: "Artifact intensity trend"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Peak optical-motion and EEG-burst heuristic intensity over the session"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    Rectangle {
                        Layout.preferredWidth: 96
                        Layout.preferredHeight: 30
                        radius: 15
                        color: Math.max(session.opticalMotionIntensity, session.eegArtifactIntensity) >= 65 ? theme.surfaceAlt : theme.successSoft
                        border.width: 1
                        border.color: Math.max(session.opticalMotionIntensity, session.eegArtifactIntensity) >= 65 ? theme.error : theme.successBorder
                        Text {
                            anchors.centerIn: parent
                            text: Math.round(Math.max(session.opticalMotionIntensity, session.eegArtifactIntensity)) + "% peak"
                            color: Math.max(session.opticalMotionIntensity, session.eegArtifactIntensity) >= 65 ? theme.error : theme.successText
                            font.pixelSize: 11
                            font.weight: Font.Medium
                        }
                    }
                }

                TrendChart {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    values: session.artifactTrend
                    lineColor: theme.warning
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 68
                    spacing: 14
                    Column {
                        Layout.fillWidth: true
                        spacing: 3
                        Text { text: "Optical motion"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: Math.round(session.opticalMotionIntensity) + "% peak"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                        Text { text: session.opticalMotionBurden.toFixed(1) + "% recent samples flagged"; color: theme.textSecondary; font.pixelSize: 11 }
                    }
                    Rectangle { Layout.preferredWidth: 1; Layout.preferredHeight: 48; color: theme.line }
                    Column {
                        Layout.fillWidth: true
                        spacing: 3
                        Text { text: "EEG burst"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: Math.round(session.eegArtifactIntensity) + "% peak"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                        Text { text: session.eegArtifactBurden.toFixed(1) + "% recent samples flagged"; color: theme.textSecondary; font.pixelSize: 11 }
                    }
                    Rectangle { Layout.preferredWidth: 1; Layout.preferredHeight: 48; color: theme.line }
                    Column {
                        Layout.fillWidth: true
                        spacing: 3
                        Text { text: "Detection basis"; color: theme.textMuted; font.pixelSize: 10 }
                        Text { text: "robust sudden-change cues"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                        Text { text: "operator review, not automatic rejection"; color: theme.textSecondary; font.pixelSize: 11 }
                    }
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 212

            ColumnLayout {
                anchors.fill: parent
                spacing: 11

                RowLayout {
                    Layout.fillWidth: true
                    Column {
                        Layout.fillWidth: true
                        Text { text: "Optical data integrity"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Temporal availability of finite positive zeroth moments across channels"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    Text {
                        text: session.opticalDataAvailability.toFixed(1) + "%"
                        color: session.opticalDataAvailability >= 95 ? theme.success : theme.warning
                        font.pixelSize: 22
                        font.weight: Font.DemiBold
                    }
                }

                Item {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 9
                    Rectangle { anchors.fill: parent; radius: 5; color: theme.line }
                    Rectangle {
                        anchors.left: parent.left
                        height: parent.height
                        radius: 5
                        width: parent.width * Math.max(0, Math.min(100, session.opticalDataAvailability)) / 100
                        color: session.opticalDataAvailability >= 95 ? theme.success : theme.warning
                        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 12
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 66
                        radius: 10
                        color: theme.surfaceAlt
                        border.width: 1
                        border.color: theme.border
                        Column {
                            anchors.fill: parent
                            anchors.margins: 11
                            spacing: 4
                            Text { text: "Intermittent channels"; color: theme.textMuted; font.pixelSize: 10 }
                            Text { text: session.opticalIntermittentChannels; color: theme.text; font.pixelSize: 18; font.weight: Font.DemiBold }
                            Text { text: "20–95% temporal availability"; color: theme.textSecondary; font.pixelSize: 10 }
                        }
                    }
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 66
                        radius: 10
                        color: theme.surfaceAlt
                        border.width: 1
                        border.color: theme.border
                        Column {
                            anchors.fill: parent
                            anchors.margins: 11
                            spacing: 4
                            Text { text: "Coverage heuristic"; color: theme.textMuted; font.pixelSize: 10 }
                            Text { text: Math.round(session.opticalQuality) + "%"; color: theme.text; font.pixelSize: 18; font.weight: Font.DemiBold }
                            Text { text: session.validChannels + " channels have usable moments"; color: theme.textSecondary; font.pixelSize: 10 }
                        }
                    }
                }

                Text {
                    Layout.fillWidth: true
                    text: "Dropout and motion cues identify periods requiring operator review; they do not repair signals or prove physiological noise origin."
                    color: theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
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
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 11

                Column {
                    Layout.fillWidth: true
                    Text { text: "Alert center"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { width: parent.width; text: "Transparent heuristic alerts ordered by detection rules"; color: theme.textMuted; font.pixelSize: 10; elide: Text.ElideRight }
                }

                Repeater {
                    model: session.alertModel
                    delegate: Rectangle {
                        required property var modelData
                        Layout.fillWidth: true
                        Layout.preferredHeight: 78
                        radius: 11
                        color: theme.surfaceAlt
                        border.width: 1
                        border.color: qualityPage.severityColor(modelData.severity)

                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 11
                            spacing: 10
                            Rectangle {
                                Layout.preferredWidth: 8
                                Layout.preferredHeight: 8
                                radius: 4
                                color: qualityPage.severityColor(modelData.severity)
                            }
                            Column {
                                Layout.fillWidth: true
                                spacing: 4
                                RowLayout {
                                    Layout.fillWidth: true
                                    Text {
                                        text: modelData.title
                                        color: theme.text
                                        font.pixelSize: 12
                                        font.weight: Font.DemiBold
                                        Layout.fillWidth: true
                                        elide: Text.ElideRight
                                    }
                                    Text {
                                        text: modelData.severity
                                        color: qualityPage.severityColor(modelData.severity)
                                        font.pixelSize: 9
                                        font.weight: Font.Medium
                                    }
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.detail
                                    color: theme.textMuted
                                    font.pixelSize: 10
                                    wrapMode: Text.WordWrap
                                    maximumLineCount: 2
                                    elide: Text.ElideRight
                                }
                            }
                        }
                    }
                }

                Item { Layout.fillHeight: true }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: alertNote.implicitHeight + 18
                    radius: 9
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: theme.border
                    Text {
                        id: alertNote
                        anchors.fill: parent
                        anchors.margins: 9
                        text: "Alerts are conservative quality cues derived from sudden-change, variance, contact, and availability heuristics. They are not artifact-corrected physiology or diagnostic classifications."
                        color: theme.textMuted
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 270

            ColumnLayout {
                anchors.fill: parent
                spacing: 10

                Column {
                    Layout.fillWidth: true
                    Text { text: "EEG stability"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { width: parent.width; text: "Derivative-outlier, variance, noise, and contact checks"; color: theme.textMuted; font.pixelSize: 10; elide: Text.ElideRight }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Artifact intensity"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: Math.round(session.eegArtifactIntensity) + "%"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Recent artifact burden"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eegArtifactBurden.toFixed(1) + "%"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                }
                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Flat channels"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eegFlatChannels; color: session.eegFlatChannels ? theme.warning : theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Noisy channels"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eegNoisyChannels; color: session.eegNoisyChannels ? theme.info : theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Low-contact channels"; color: theme.textSecondary; font.pixelSize: 11 }
                    Item { Layout.fillWidth: true }
                    Text { text: session.eegLowContactChannels; color: session.eegLowContactChannels ? theme.warning : theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                }

                Item { Layout.fillHeight: true }

                Text {
                    Layout.fillWidth: true
                    text: "Unpopulated EEG slots remain excluded. Flat/noise labels describe measurement behavior only and should be checked against contact quality before interpretation."
                    color: theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }
            }
        }
    }
}
