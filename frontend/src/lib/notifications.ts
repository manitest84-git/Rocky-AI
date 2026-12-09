import { getApiUrl, getAuthHeader } from './api';

const notifiedIds = new Set<string>();

export async function requestNotificationPermission(): Promise<boolean> {
  if (typeof window === 'undefined') return false;
  if ('Notification' in window) {
    if (Notification.permission === 'granted') return true;
    if (Notification.permission !== 'denied') {
      const res = await Notification.requestPermission();
      return res === 'granted';
    }
  }
  return false;
}

export async function showNativeAlert(title: string, body: string) {
  if (typeof window === 'undefined') return;
  try {
    const cap = (window as any).Capacitor;
    if (cap?.Plugins?.LocalNotifications) {
      await cap.Plugins.LocalNotifications.schedule({
        notifications: [{ title, body, id: Math.floor(Math.random() * 100000), schedule: { at: new Date(Date.now() + 200) } }],
      });
      return;
    }
  } catch {
    // Fallback to Web Notification
  }
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification(title, { body, icon: '/icon.svg' });
  }
}

export async function pollDueNotifications() {
  try {
    const res = await fetch(`${getApiUrl()}/api/notifications/due`, { headers: { ...getAuthHeader() } });
    if (!res.ok) return [];
    const data = await res.json();
    const alerts = data.alerts || [];
    for (const a of alerts) {
      if (!notifiedIds.has(a.id)) {
        notifiedIds.add(a.id);
        await showNativeAlert(a.title, a.body);
      }
    }
    return alerts;
  } catch {
    return [];
  }
}
