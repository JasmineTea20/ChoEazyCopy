using System;
using System.Globalization;
using System.Resources;
using System.Threading;

namespace ChoEazyCopy.Localization
{
    /// <summary>
    /// Central access point for localized UI strings (Properties\Strings.resx / Strings.zh-CN.resx).
    /// Generated properties live in Properties\Strings.Designer.cs and read through this class.
    /// </summary>
    public static class Loc
    {
        public const string EnglishCulture = "";
        public const string ChineseCulture = "zh-CN";

        private static ResourceManager _rm = new ResourceManager("ChoEazyCopy.Properties.Strings", typeof(Loc).Assembly);

        public static ResourceManager ResourceManager { get { return _rm; } }

        /// <summary>Current UI culture used for lookups (falls back to English when empty).</summary>
        public static string CurrentCultureName
        {
            get { return Thread.CurrentThread.CurrentUICulture.Name; }
        }

        public static string Get(string key)
        {
            if (string.IsNullOrEmpty(key)) return key;
            string s = null;
            try { s = _rm.GetString(key, Thread.CurrentThread.CurrentUICulture); }
            catch { }
            return s ?? key;
        }

        /// <summary>Format helper: Loc.F("Key", arg0, arg1).</summary>
        public static string F(string key, params object[] args)
        {
            string s = Get(key);
            if (args == null || args.Length == 0) return s;
            try { return string.Format(CultureInfo.CurrentCulture, s, args); }
            catch { return s; }
        }

        /// <summary>Apply the UI culture for the whole process.</summary>
        public static void ApplyCulture(string cultureName)
        {
            CultureInfo ci;
            if (string.IsNullOrEmpty(cultureName) || string.Equals(cultureName, "en", StringComparison.OrdinalIgnoreCase))
                ci = CultureInfo.InvariantCulture;
            else
                ci = CultureInfo.GetCultureInfo(cultureName);

            Thread.CurrentThread.CurrentUICulture = ci;
            Thread.CurrentThread.CurrentCulture = CultureInfo.GetCultureInfo(
                string.IsNullOrEmpty(cultureName) || string.Equals(cultureName, "en", StringComparison.OrdinalIgnoreCase) ? "en-US" : cultureName);
            CultureInfo.DefaultThreadCurrentUICulture = ci;
            CultureInfo.DefaultThreadCurrentCulture = Thread.CurrentThread.CurrentCulture;
        }
    }
}
