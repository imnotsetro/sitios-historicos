<template>
  <div class="mt-8 flex relative lg:mt-0 lg:py-2 lg:pr-0 lg:pb-4 lg:pl-[calc(var(--spacing-section-gap)/2)] before:lg:content-[''] before:lg:border-l before:lg:border-gray-300 dark:before:lg:border-gray-700 before:lg:absolute before:lg:left-0 before:lg:bottom-[calc(50%+25px)] before:lg:h-[calc(50%-25px)] after:lg:content-[''] after:lg:border-l after:lg:border-gray-300 dark:after:lg:border-gray-700 after:lg:absolute after:lg:left-0 after:lg:top-[calc(50%+25px)] after:lg:h-[calc(50%-25px)] first:before:lg:hidden last:after:lg:hidden">
    <i class="flex items-center justify-center w-8 h-8 text-vt-indigo dark:text-white lg:top-[calc(50%-25px)] lg:left-[-26px] lg:absolute lg:border lg:border-gray-300 dark:lg:border-gray-700 lg:bg-white dark:lg:bg-vt-black lg:rounded-lg lg:w-[50px] lg:h-[50px]">
      <slot name="icon"></slot>
    </i>
    <div class="flex-1 ml-4">
      <h3 class="text-xl font-medium mb-2 text-vt-indigo dark:text-white">
        <slot name="heading"></slot>
      </h3>
      <slot></slot>
    </div>
  </div>
</template>