package UI

import (
	"image"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
)

type Widget interface {
	Draw(screen *ebiten.Image, bounds image.Rectangle)
	Update()
	GetMinSize() image.Point
}

type Layout interface {
	DrawChildren(screen *ebiten.Image, bounds image.Rectangle, children []Widget)
	GetMinSize(children []Widget) image.Point
}

const (
	LayoutEqual = iota
	LayoutMinimum
)

type HBox struct {
	Padding    int
	LayoutMode int
}

func (l *HBox) DrawChildren(screen *ebiten.Image, bounds image.Rectangle, children []Widget) {
	if len(children) == 0 {
		return
	}

	totalPadding := l.Padding * (len(children) - 1)
	availableWidth := bounds.Dx() - totalPadding
	currentX := bounds.Min.X

	for _, child := range children {
		minSize := child.GetMinSize()
		var childWidth int

		if l.LayoutMode == LayoutEqual {
			childWidth = availableWidth / len(children)
		} else {
			childWidth = minSize.X
		}

		childRect := image.Rect(
			currentX,
			bounds.Min.Y,
			currentX+childWidth,
			bounds.Min.Y+minSize.Y,
		)
		child.Draw(screen, childRect)
		currentX += childWidth + l.Padding
	}
}

func (l *HBox) GetMinSize(children []Widget) image.Point {
	var size image.Point
	for i, child := range children {
		childSize := child.GetMinSize()
		size.X += childSize.X
		if i > 0 {
			size.X += l.Padding
		}
		if childSize.Y > size.Y {
			size.Y = childSize.Y
		}
	}
	return size
}

type Container struct {
	Children []Widget
	Layout   Layout
}

func (c *Container) Draw(screen *ebiten.Image, bounds image.Rectangle) {
	if c.Layout != nil {
		c.Layout.DrawChildren(screen, bounds, c.Children)
	}
}

func (c *Container) Update() {
	for _, child := range c.Children {
		child.Update()
	}
}

func (c *Container) GetMinSize() image.Point {
	if c.Layout != nil {
		return c.Layout.GetMinSize(c.Children)
	}
	return image.Point{}
}

func (c *Container) AddChild(child Widget) {
	c.Children = append(c.Children, child)
}

type IconButton struct {
	sprite  *ebiten.Image
	bounds  image.Rectangle
	OnClick func()
	hovered bool
}

func NewIconButton(path string, size int) *IconButton {
	sprite, err := loadSVG(path, size, size, "#808080")
	if err != nil {
		sprite = ebiten.NewImage(size, size)
	}
	return &IconButton{
		sprite: sprite,
		bounds: sprite.Bounds(),
	}
}

func (b *IconButton) GetMinSize() image.Point {
	return b.sprite.Bounds().Size()
}

func (b *IconButton) Update() {
	cursor := image.Pt(ebiten.CursorPosition())
	b.hovered = cursor.In(b.bounds)

	if b.hovered && inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft) {
		if b.OnClick != nil {
			b.OnClick()
		}
	}
}

func (b *IconButton) Draw(screen *ebiten.Image, bounds image.Rectangle) {
	b.bounds = bounds
	opts := &ebiten.DrawImageOptions{}

	spriteSize := b.sprite.Bounds().Size()
	offsetX := bounds.Min.X + (bounds.Dx()-spriteSize.X)/2
	offsetY := bounds.Min.Y + (bounds.Dy()-spriteSize.Y)/2
	opts.GeoM.Translate(float64(offsetX), float64(offsetY))

	if b.hovered {
		opts.ColorScale.Scale(1.3, 1.3, 1.3, 1.0)
	}
	screen.DrawImage(b.sprite, opts)
}