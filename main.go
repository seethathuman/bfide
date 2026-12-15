package main

import (
	"image/color"

	"github.com/hajimehoshi/ebiten/v2"
	"seethathuman.github.com/bfide/UI"
)

type State struct{
    root UI.Widget
}

func (state *State) Update() error {
    state.root.Update()
	return nil
}

func (state *State) Draw(screen *ebiten.Image) {
    screen.Fill(color.RGBA{12, 5, 24, 255})
    state.root.Draw(screen, screen.Bounds())
}

func (state *State) Layout(outsideWidth, outsideHeight int) (screenWidth, screenHeight int) {
	return outsideWidth, outsideHeight
}

func main() {
	ebiten.SetWindowSize(1200, 600)
	ebiten.SetWindowTitle("bfide")
    ebiten.SetWindowResizingMode(ebiten.WindowResizingModeEnabled)
    
    state := &State{}
    
    root := &UI.Container{}
    state.root = root
    
    playButton := UI.NewIconButton("./icons/play.svg", 32)
   
    root.AddChild(playButton)
    root.Layout = &UI.HBox{
        Padding: 4,
        LayoutMode: UI.LayoutMinimum,
    }
    
    ebiten.RunGame(state)
}
