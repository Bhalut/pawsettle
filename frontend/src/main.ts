import { createApp } from 'vue';
import { createPinia, setActivePinia } from 'pinia';
import './style.css';
import App from './App.vue';
import router from './router';
import { useAuthStore } from './store/auth';

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
setActivePinia(pinia);
app.use(router);

const auth = useAuthStore();
void auth.initialize();

app.mount('#app');
