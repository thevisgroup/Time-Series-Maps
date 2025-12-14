<template>
  <fwb-navbar solid>
    <template #logo><strong>Time Series Map</strong></template>
    <template #default="{ isShowMenu }">
      <fwb-navbar-collapse :is-show-menu="isShowMenu">
        <fwb-navbar-link is-active link="/"> Home </fwb-navbar-link>
        <fwb-navbar-link link="/threshold"> Threshold </fwb-navbar-link>
        <fwb-navbar-link link="#">
          <fwb-dropdown>
            <template #trigger>
              <span>Sharp Change</span>
            </template>
            <fwb-list-group>
              <fwb-list-group-item>
                <fwb-navbar-link link="/sharp-changes?m=true">
                  Sharp Rise
                </fwb-navbar-link>
              </fwb-list-group-item>
              <fwb-list-group-item>
                <fwb-navbar-link link="/sharp-changes?m=false">
                  Sharp Fall
                </fwb-navbar-link>
              </fwb-list-group-item>
            </fwb-list-group>
          </fwb-dropdown>
        </fwb-navbar-link>
        <fwb-navbar-link link="/bell-curves"> Bell Curve </fwb-navbar-link>
      </fwb-navbar-collapse>
    </template>
  </fwb-navbar>
</template>

<script setup>
import {
  FwbNavbar,
  FwbNavbarCollapse,
  FwbNavbarLink,
  FwbDropdown,
  FwbListGroup,
  FwbListGroupItem,
} from "flowbite-vue";
</script>