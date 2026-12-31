import QtQuick

Canvas {
    id: chart
    property var redValues: []
    property var infraredValues: []

    onRedValuesChanged: requestPaint()
    onInfraredValuesChanged: requestPaint()
    onWidthChanged: requestPaint()
    onHeightChanged: requestPaint()

    Connections {
        target: theme
        function onChanged() { requestPaint() }
    }

    function drawSeries(ctx, values, color) {
        if (!values || values.length < 2)
            return
        ctx.strokeStyle = color
        ctx.lineWidth = 2
        ctx.beginPath()
        for (var i = 0; i < values.length; i++) {
            var x = i / (values.length - 1) * width
            var y = height - (Math.max(0, Math.min(100, values[i])) / 100) * height
            if (i === 0) ctx.moveTo(x, y)
            else ctx.lineTo(x, y)
        }
        ctx.stroke()
    }

    onPaint: {
        var ctx = getContext("2d")
        ctx.reset()
        ctx.clearRect(0, 0, width, height)
        ctx.fillStyle = theme.canvasBg
        ctx.fillRect(0, 0, width, height)
        ctx.strokeStyle = theme.chartLine
        ctx.lineWidth = 1
        for (var gy = 0; gy <= 4; gy++) {
            ctx.beginPath()
            ctx.moveTo(0, gy * height / 4)
            ctx.lineTo(width, gy * height / 4)
            ctx.stroke()
        }
        ctx.strokeStyle = theme.gridLine
        ctx.beginPath()
        ctx.moveTo(0, height / 2)
        ctx.lineTo(width, height / 2)
        ctx.stroke()
        drawSeries(ctx, redValues, theme.seriesPrimary)
        drawSeries(ctx, infraredValues, theme.seriesSecondary)
    }
}
