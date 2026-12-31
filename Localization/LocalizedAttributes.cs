using System;
using System.ComponentModel;

namespace ChoEazyCopy.Localization
{
    /// <summary>Description attribute whose value is a resource key (Properties\Strings.resx).</summary>
    [AttributeUsage(AttributeTargets.All)]
    public class LocalizedDescriptionAttribute : DescriptionAttribute
    {
        public LocalizedDescriptionAttribute(string key) : base(key) { }
        public override string Description { get { return Loc.Get(base.Description); } }
    }

    /// <summary>DisplayName attribute whose value is a resource key.</summary>
    [AttributeUsage(AttributeTargets.All)]
    public class LocalizedDisplayNameAttribute : DisplayNameAttribute
    {
        public LocalizedDisplayNameAttribute(string key) : base(key) { }
        public override string DisplayName { get { return Loc.Get(base.DisplayName); } }
    }

    /// <summary>Category attribute whose value is a resource key.</summary>
    [AttributeUsage(AttributeTargets.All)]
    public class LocalizedCategoryAttribute : CategoryAttribute
    {
        public LocalizedCategoryAttribute(string key) : base(key) { }
        protected override string GetLocalizedString(string value) { return Loc.Get(value); }
    }
}
