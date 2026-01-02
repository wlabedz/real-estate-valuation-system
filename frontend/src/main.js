import '@fontsource/manrope/400.css'
import './main.css'

import router from './router';

import { createApp } from 'vue'
import App from './App.vue'
import Toast from 'vue-toastification';
import { createPinia } from 'pinia';
import 'leaflet/dist/leaflet.css';
import 'leaflet/dist/leaflet.js';

import 'vue-toastification/dist/index.css';

import { library } from '@fortawesome/fontawesome-svg-core'
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'
import { faGlobe, faUser, faLocationDot, faExpand, faReply, faTimes, faChartArea, faChartBar, faFire, faCircleXmark, faPaperPlane, faCircleQuestion, faMapLocationDot, faBullseye, faHandHoldingHeart, faBalanceScale, faHeadset, fa1, fa2, fa3, fa4, faChartLine, faPlus, faMoneyBillTrendUp, faBoxOpen, faPen, faTrash,faAnglesUp, faAnglesDown, faEquals, faArchive, faRefresh, faClockRotateLeft, faMagnifyingGlass, faHouse, faUserPlus, faKey, faRightToBracket, faUserGear, faRightFromBracket , faUserCircle} from '@fortawesome/free-solid-svg-icons'

library.add(faUser, faGlobe, faExpand, faLocationDot, faHouse, faPlus, faTimes, faChartArea, faChartBar, faFire, faCircleXmark, faPaperPlane, faReply, faCircleQuestion, faMapLocationDot, faBullseye, faHandHoldingHeart, faBalanceScale, faHeadset, fa1, fa2, fa3, fa4, faChartLine, faBoxOpen, faMoneyBillTrendUp, faPen, faTrash, faAnglesUp, faAnglesDown, faEquals, faArchive, faRefresh, faClockRotateLeft, faMagnifyingGlass, faKey, faRightToBracket, faRightFromBracket, faUserGear, faUserCircle, faUserPlus);


const app = createApp(App);


const options = {
    position: 'top-right',
    timeout: 3000,
    closeOnClick: true,
    pauseOnHover: true,
    draggable: true
};



app.use(createPinia());
app.use(router);
app.use(Toast,options);
app.component('font-awesome-icon', FontAwesomeIcon)
app.mount('#app');