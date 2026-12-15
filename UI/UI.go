package UI

import (
	"bytes"
	"image"
	"image/color"
	"os"
	"regexp"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/text/v2"
	"github.com/srwiley/oksvg"
	"github.com/srwiley/rasterx"
)

var currentColorRegex = regexp.MustCompile(`(?i)currentcolor`)

func loadSVG(path string, width, height int, hexColor string) (*ebiten.Image, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}

	// Replace CSS currentColor with an explicit hex color (e.g. "#ffffff")
	if hexColor == "" {
		hexColor = "#ffffff"
	}
	data = currentColorRegex.ReplaceAll(data, []byte(hexColor))

	icon, err := oksvg.ReadIconStream(bytes.NewReader(data))
	if err != nil {
		return nil, err
	}

	icon.SetTarget(0, 0, float64(width), float64(height))
	rgba := image.NewRGBA(image.Rect(0, 0, width, height))
	scanner := rasterx.NewScannerGV(width, height, rgba, rgba.Bounds())
	raster := rasterx.NewDasher(width, height, scanner)
	icon.Draw(raster, 1.0)

	return ebiten.NewImageFromImage(rgba), nil
}

func DrawAt(screen *ebiten.Image, icon *ebiten.Image, x, y int) image.Rectangle{
    op := &ebiten.DrawImageOptions{}
    op.GeoM.Translate(float64(x), float64(y))
    screen.DrawImage(icon, op)
    
    return icon.Bounds().Add(image.Pt(x, y))
}

func IsInside(x, y int, bounds image.Rectangle) bool {
    xA , yA, xB, yB := bounds.Min.X, bounds.Min.Y, bounds.Max.X, bounds.Max.Y
    return xA <= x && x <= xB && yA <= y && y <= yB
}

func DrawText(screen *ebiten.Image, source *text.GoTextFaceSource, size float64, x, y int, col color.Color, msg string) {
    	op := &text.DrawOptions{}
    	op.GeoM.Translate(float64(x), float64(y))
    	face := &text.GoTextFace{
        	Source: source,
        	Size:   size,
        }
    	text.Draw(screen, msg, face, op)
    	text.Measure(msg, face, 2)
}
