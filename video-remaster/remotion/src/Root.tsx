import {Composition} from 'remotion';
import {S01Laptop, S01_FRAMES} from './scenes/S01Laptop';
import {S02Tags, S02_FRAMES} from './scenes/S02Tags';
import {S03Wall} from './scenes/S03Wall';
import {S04Title, S04_FRAMES} from './scenes/S04Title';
import {S05Jam, S05_FRAMES} from './scenes/S05Jam';
import {S15Hyper, S15_FRAMES} from './scenes/S15Hyper';
import {LaptopLook, LOOK_FRAMES} from './scenes/LaptopLook';

export const Root: React.FC = () => (
  <>
    <Composition id="S01" component={S01Laptop} durationInFrames={S01_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="S02" component={S02Tags} durationInFrames={S02_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="S03" component={S03Wall} durationInFrames={210} fps={30} width={1920} height={1080} />
    <Composition id="S04" component={S04Title} durationInFrames={S04_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="S05" component={S05Jam} durationInFrames={S05_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="S15" component={S15Hyper} durationInFrames={S15_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="LaptopLook" component={LaptopLook} durationInFrames={LOOK_FRAMES} fps={30} width={1920} height={1080} />
  </>
);
