import { Composition } from 'remotion';
import { Reel, ReelProps } from './Reel';
import { Viral, ViralProps } from './Viral';
import { Chat, ChatProps } from './Chat';
import { Ugc, UgcProps } from './Ugc';
import { Lanes, LanesProps } from './Lanes';
import { Cards, CardsProps } from './Cards';
import { Stick, StickProps } from './Stick';
import { Explainer, ExplainerProps } from './Explainer';
import { Doc, DocProps } from './Doc';

const defaults: ReelProps = {
  fps: 30, width: 1080, height: 1920, durationInFrames: 300,
  narration: null, music: null, captions: [], scenes: [],
};

const viralDefaults: ViralProps = {
  durationInFrames: 300, video: 'clip.mp4', videoW: 1920, videoH: 1080, clipFrames: 210,
  intro: { frames: 90, warning: false, title: '', sub: '' }, banner: '', captions: [], freeze: null, credit: '',
};

const chatDefaults: ChatProps = { durationInFrames: 270, chatName: 'the boys 🌴', messages: [] };

const ugcDefaults: UgcProps = { durationInFrames: 300, video: 'base.mp4', timer: { line1: '', line2: '', seconds: 10 }, chunks: [], pops: [], zooms: [] };

const lanesDefaults: LanesProps = {
  durationInFrames: 300, hookFrames: 75, laneFrames: 60, outroFrames: 120, states: [], mapW: 975, mapH: 610,
  week: '', title: ['', ''], lanes: [], colors: { primary: '#0066FF', secondary: '#0B1220', accent: '#FDC902' },
  cta: '', site: 'truloader.com', narration: null,
};

const cardsDefaults: CardsProps = {
  durationInFrames: 300, hookFrames: 75, outroFrames: 120, title: ['', ''], tag: '', states: [], mapW: 975, mapH: 610, items: [],
  colors: { primary: '#0066FF', secondary: '#0B1220', accent: '#FDC902' }, cta: '', site: 'truloader.com', source: '', narration: null,
};

const stickDefaults: StickProps = { durationInFrames: 300, lines: [], narration: null };

const explainerDefaults: ExplainerProps = { durationInFrames: 300, brand: 'near', kicker: '', handle: '@getnearapp', total: 5,
  colors: { bg1: '#0B0820', bg2: '#3B1E6B', accent: '#2DB2AE', hot: '#F0507F', text: '#FFFFFF' }, scenes: [] };

const docDefaults: DocProps = { durationInFrames: 300, brand: 'near', accent: '#F0507F', accent2: '#2DB2AE', handle: '@getnearapp', scenes: [] };

export const RemotionRoot: React.FC = () => (<>
  <Composition
    id="Doc"
    component={Doc}
    defaultProps={docDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Explainer"
    component={Explainer}
    defaultProps={explainerDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Stick"
    component={Stick}
    defaultProps={stickDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Cards"
    component={Cards}
    defaultProps={cardsDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Lanes"
    component={Lanes}
    defaultProps={lanesDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Ugc"
    component={Ugc}
    defaultProps={ugcDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Chat"
    component={Chat}
    defaultProps={chatDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={270}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Viral"
    component={Viral}
    defaultProps={viralDefaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames })}
  />
  <Composition
    id="Reel"
    component={Reel}
    defaultProps={defaults}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={300}
    calculateMetadata={({ props }) => ({
      durationInFrames: props.durationInFrames,
      fps: props.fps, width: props.width, height: props.height,
    })}
  />
</>);
